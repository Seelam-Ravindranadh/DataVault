import os
import sys
from datetime import datetime

# Ensure backend app modules can be imported
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
sys.path.insert(0, BACKEND_DIR)

from app.connectors.snowflake_connector import sf


def run_medallion():
    start_time = datetime.utcnow()
    execution_id = f"CLI-{start_time.strftime('%Y%m%d%H%M%S')}"

    statements = [
        ("USE DATABASE BANKING_DW", "Select database"),
        ("TRUNCATE TABLE BRONZE.BRONZE_TRANSACTIONS", "Truncate Bronze"),
        (
            """
            INSERT INTO BRONZE.BRONZE_TRANSACTIONS
            SELECT
                transaction_id,
                customer_id,
                account_id,
                transaction_date,
                UPPER(TRIM(transaction_type)),
                UPPER(TRIM(payment_channel)),
                transaction_amount,
                UPPER(TRIM(currency)),
                UPPER(TRIM(transaction_status)),
                UPPER(TRIM(source_system)),
                ingested_at
            FROM RAW.RAW_TRANSACTIONS
            """,
            "Load Bronze from Raw",
        ),
        (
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
                    WHERE transaction_id IS NOT NULL
                      AND customer_id IS NOT NULL
                      AND transaction_amount >= 0
                ) WHERE rn = 1
            ) src
            ON tgt.transaction_id = src.transaction_id
            WHEN MATCHED THEN UPDATE SET
                tgt.customer_id = src.customer_id,
                tgt.account_id = src.account_id,
                tgt.transaction_date = src.transaction_date,
                tgt.transaction_type = src.transaction_type,
                tgt.payment_channel = src.payment_channel,
                tgt.transaction_amount = src.transaction_amount,
                tgt.currency = src.currency,
                tgt.transaction_status = src.transaction_status,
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
            "Merge into Silver (deduplicated)",
        ),
        ("TRUNCATE TABLE GOLD.GOLD_DAILY_TRANSACTIONS", "Truncate Gold Daily"),
        (
            """
            INSERT INTO GOLD.GOLD_DAILY_TRANSACTIONS (
                transaction_date, total_transactions, total_amount, failed_transactions
            )
            SELECT
                TO_DATE(transaction_date),
                COUNT(*),
                SUM(transaction_amount),
                SUM(CASE WHEN transaction_status = 'FAILED' THEN 1 ELSE 0 END)
            FROM SILVER.SILVER_TRANSACTIONS
            GROUP BY TO_DATE(transaction_date)
            ORDER BY TO_DATE(transaction_date) DESC
            """,
            "Load Gold Daily Summary",
        ),
        ("TRUNCATE TABLE GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY", "Truncate Gold Channels"),
        (
            """
            INSERT INTO GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY (
                payment_channel, total_transactions, total_amount
            )
            SELECT
                payment_channel,
                COUNT(*),
                SUM(transaction_amount)
            FROM SILVER.SILVER_TRANSACTIONS
            GROUP BY payment_channel
            ORDER BY SUM(transaction_amount) DESC
            """,
            "Load Gold Payment Channel Summary",
        ),
        ("TRUNCATE TABLE GOLD.GOLD_SUSPICIOUS_TRANSACTIONS", "Truncate Gold Fraud"),
        (
            """
            INSERT INTO GOLD.GOLD_SUSPICIOUS_TRANSACTIONS (
                transaction_id,
                customer_id,
                transaction_amount,
                fraud_rule_triggered,
                risk_level,
                review_status,
                detection_date
            )
            SELECT
                transaction_id,
                customer_id,
                transaction_amount,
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
                'PENDING_REVIEW',
                CURRENT_TIMESTAMP()
            FROM SILVER.SILVER_TRANSACTIONS
            WHERE transaction_amount >= 150000
               OR (transaction_status = 'FAILED' AND transaction_amount >= 50000)
            """,
            "Load Gold Suspicious Transactions (Step 11)",
        ),
    ]

    with sf.get_connection() as conn:
        with conn.cursor() as cur:
            for sql, label in statements:
                print(f"Running: {label}...")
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
                    "CLI_MEDALLION_PIPELINE",
                    "GOLD_COMPLETE",
                    start_time,
                    datetime.utcnow(),
                    "COMPLETED",
                    None,
                ),
            )

    print(
        f"Done! Execution ID: {execution_id} | "
        f"Silver rows: {silver_count} | Flagged fraud rows: {fraud_count}"
    )


if __name__ == "__main__":
    run_medallion()
