from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/pipeline", tags=["Pipeline Monitoring"])


@router.get("/history")
def pipeline_history(_: dict = Depends(get_current_user)):
    return sf.fetch_all(
        """
        WITH dedup AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY execution_id ORDER BY start_time DESC) AS rn
            FROM BANKING_DW.AUDIT.PIPELINE_EXECUTION_LOG
        )
        SELECT
            execution_id,
            status,
            start_time,
            end_time AS completion_time,
            CASE
                WHEN end_time IS NOT NULL AND start_time IS NOT NULL
                THEN CONCAT(DATEDIFF('second', start_time, end_time), 's')
                ELSE '—'
            END AS duration,
            0 AS records_processed,
            COALESCE(error_message, 'None') AS failure_message
        FROM dedup
        WHERE rn = 1
        ORDER BY start_time DESC
        LIMIT 50
        """
    )


@router.post("/run")
def run_pipeline(_: dict = Depends(get_current_user)):
    start_time = datetime.utcnow()
    execution_id = f"RUN-{start_time.strftime('%Y%m%d%H%M%S')}"
    statements = [
        "USE DATABASE BANKING_DW",
        "TRUNCATE TABLE BRONZE.BRONZE_TRANSACTIONS",
        """
        INSERT INTO BRONZE.BRONZE_TRANSACTIONS
        SELECT
            transaction_id, customer_id, account_id, transaction_date,
            UPPER(TRIM(transaction_type)), UPPER(TRIM(payment_channel)),
            transaction_amount, UPPER(TRIM(currency)),
            UPPER(TRIM(transaction_status)), UPPER(TRIM(source_system)),
            ingested_at
        FROM RAW.RAW_TRANSACTIONS
        """,
        """
        MERGE INTO SILVER.SILVER_TRANSACTIONS tgt
        USING (
            SELECT * FROM (
                SELECT
                    transaction_id, customer_id, account_id, transaction_date,
                    transaction_type, payment_channel,
                    COALESCE(transaction_amount, 0) AS transaction_amount,
                    COALESCE(currency, 'INR') AS currency,
                    transaction_status, source_system,
                    ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY ingested_at DESC) AS rn
                FROM BRONZE.BRONZE_TRANSACTIONS
                WHERE transaction_id IS NOT NULL AND customer_id IS NOT NULL AND transaction_amount >= 0
            ) WHERE rn = 1
        ) src
        ON tgt.transaction_id = src.transaction_id
        WHEN MATCHED THEN UPDATE SET
            tgt.customer_id = src.customer_id, tgt.account_id = src.account_id,
            tgt.transaction_date = src.transaction_date, tgt.transaction_type = src.transaction_type,
            tgt.payment_channel = src.payment_channel, tgt.transaction_amount = src.transaction_amount,
            tgt.currency = src.currency, tgt.transaction_status = src.transaction_status,
            tgt.source_system = src.source_system
        WHEN NOT MATCHED THEN INSERT (
            transaction_id, customer_id, account_id, transaction_date,
            transaction_type, payment_channel, transaction_amount,
            currency, transaction_status, source_system
        ) VALUES (
            src.transaction_id, src.customer_id, src.account_id, src.transaction_date,
            src.transaction_type, src.payment_channel, src.transaction_amount,
            src.currency, src.transaction_status, src.source_system
        )
        """,
        "TRUNCATE TABLE GOLD.GOLD_DAILY_TRANSACTIONS",
        """
        INSERT INTO GOLD.GOLD_DAILY_TRANSACTIONS (
            transaction_date, total_transactions, total_amount, failed_transactions
        )
        SELECT TO_DATE(transaction_date), COUNT(*), SUM(transaction_amount),
               SUM(CASE WHEN transaction_status = 'FAILED' THEN 1 ELSE 0 END)
        FROM SILVER.SILVER_TRANSACTIONS
        GROUP BY TO_DATE(transaction_date)
        ORDER BY TO_DATE(transaction_date) DESC
        """,
        "TRUNCATE TABLE GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY",
        """
        INSERT INTO GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY (
            payment_channel, total_transactions, total_amount
        )
        SELECT payment_channel, COUNT(*), SUM(transaction_amount)
        FROM SILVER.SILVER_TRANSACTIONS
        GROUP BY payment_channel
        ORDER BY SUM(transaction_amount) DESC
        """,
        "TRUNCATE TABLE GOLD.GOLD_SUSPICIOUS_TRANSACTIONS",
        """
        INSERT INTO GOLD.GOLD_SUSPICIOUS_TRANSACTIONS (
            transaction_id, customer_id, transaction_amount,
            fraud_rule_triggered, risk_level, review_status, detection_date
        )
        SELECT
            transaction_id, customer_id, transaction_amount,
            CASE
                WHEN transaction_amount >= 300000 THEN 'Very high transaction amount (>= 300,000 INR)'
                WHEN transaction_amount >= 150000 THEN 'High-value outlier (>= 150,000 INR)'
                ELSE 'Large failed transaction'
            END,
            CASE
                WHEN transaction_amount >= 300000 THEN 'CRITICAL'
                WHEN transaction_amount >= 150000 THEN 'HIGH'
                ELSE 'MEDIUM'
            END,
            'PENDING_REVIEW', CURRENT_TIMESTAMP()
        FROM SILVER.SILVER_TRANSACTIONS
        WHERE transaction_amount >= 150000
           OR (transaction_status = 'FAILED' AND transaction_amount >= 50000)
        """,
    ]

    try:
        with sf.get_connection() as conn:
            with conn.cursor() as cur:
                for sql in statements:
                    cur.execute(sql)
                cur.execute("SELECT COUNT(*) FROM SILVER.SILVER_TRANSACTIONS")
                silver_count = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM GOLD.GOLD_SUSPICIOUS_TRANSACTIONS")
                fraud_count = cur.fetchone()[0]

                cur.execute(
                    """
                    INSERT INTO BANKING_DW.AUDIT.PIPELINE_EXECUTION_LOG
                        (execution_id, pipeline_name, stage_name, start_time, end_time, status, error_message)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        execution_id,
                        "MEDALLION_PIPELINE",
                        "GOLD_COMPLETE",
                        start_time,
                        datetime.utcnow(),
                        "COMPLETED",
                        None,
                    ),
                )
        return {
            "status": "SUCCESS",
            "execution_id": execution_id,
            "silver_transactions": silver_count,
            "flagged_fraud": fraud_count,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {exc}")
