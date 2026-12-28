import os
import sys

ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")

os.chdir(BACKEND_DIR)
sys.path.insert(0, BACKEND_DIR)

from app.connectors.snowflake_connector import sf

SQL_STATEMENTS = [
    "USE DATABASE BANKING_DW",

    # 1. BRONZE Layer: Raw copy with standardized column types & ingestion metadata
    """
    CREATE TABLE IF NOT EXISTS BRONZE.BRONZE_TRANSACTIONS AS
    SELECT
        transaction_id,
        customer_id,
        account_id,
        transaction_date,
        UPPER(TRIM(transaction_type))   AS transaction_type,
        UPPER(TRIM(payment_channel))    AS payment_channel,
        transaction_amount,
        UPPER(TRIM(currency))           AS currency,
        UPPER(TRIM(transaction_status)) AS transaction_status,
        UPPER(TRIM(source_system))      AS source_system,
        ingested_at
    FROM RAW.RAW_TRANSACTIONS
    WHERE 1=0
    """,
    "TRUNCATE TABLE BRONZE.BRONZE_TRANSACTIONS",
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

    # 2. SILVER Layer: Deduplicated, cleaned incremental MERGE
    """
    MERGE INTO SILVER.SILVER_TRANSACTIONS tgt
    USING (
        SELECT *
        FROM (
            SELECT
                transaction_id,
                customer_id,
                account_id,
                transaction_date,
                transaction_type,
                payment_channel,
                COALESCE(transaction_amount, 0) AS transaction_amount,
                COALESCE(currency, 'INR')       AS currency,
                transaction_status,
                source_system,
                ROW_NUMBER() OVER (
                    PARTITION BY transaction_id
                    ORDER BY ingested_at DESC
                ) AS rn
            FROM BRONZE.BRONZE_TRANSACTIONS
            WHERE transaction_id IS NOT NULL
              AND customer_id IS NOT NULL
              AND transaction_amount >= 0
        )
        WHERE rn = 1
    ) src
    ON tgt.transaction_id = src.transaction_id
    WHEN MATCHED THEN UPDATE SET
        tgt.customer_id        = src.customer_id,
        tgt.account_id         = src.account_id,
        tgt.transaction_date   = src.transaction_date,
        tgt.transaction_type   = src.transaction_type,
        tgt.payment_channel    = src.payment_channel,
        tgt.transaction_amount = src.transaction_amount,
        tgt.currency           = src.currency,
        tgt.transaction_status = src.transaction_status,
        tgt.source_system      = src.source_system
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

    # 3. GOLD Layer: Daily transaction summary
    "TRUNCATE TABLE GOLD.GOLD_DAILY_TRANSACTIONS",
    """
    INSERT INTO GOLD.GOLD_DAILY_TRANSACTIONS (
        transaction_date, total_transactions, total_amount, failed_transactions
    )
    SELECT
        TO_DATE(transaction_date) AS transaction_date,
        COUNT(*)                  AS total_transactions,
        SUM(transaction_amount)   AS total_amount,
        SUM(CASE WHEN transaction_status = 'FAILED' THEN 1 ELSE 0 END) AS failed_transactions
    FROM SILVER.SILVER_TRANSACTIONS
    GROUP BY TO_DATE(transaction_date)
    ORDER BY transaction_date DESC
    """,

    # 4. GOLD Layer: Payment channel summary
    "TRUNCATE TABLE GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY",
    """
    INSERT INTO GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY (
        payment_channel, total_transactions, total_amount
    )
    SELECT
        payment_channel,
        COUNT(*)                AS total_transactions,
        SUM(transaction_amount) AS total_amount
    FROM SILVER.SILVER_TRANSACTIONS
    GROUP BY payment_channel
    ORDER BY total_amount DESC
    """,

    # 5. GOLD Layer: Rule-based fraud / suspicious transactions
    "TRUNCATE TABLE GOLD.GOLD_SUSPICIOUS_TRANSACTIONS",
    """
    INSERT INTO GOLD.GOLD_SUSPICIOUS_TRANSACTIONS (
        transaction_id, customer_id, transaction_date, payment_channel,
        transaction_amount, risk_level, flag_reason
    )
    SELECT
        transaction_id,
        customer_id,
        transaction_date,
        payment_channel,
        transaction_amount,
        CASE
            WHEN transaction_amount >= 300000 THEN 'CRITICAL'
            WHEN transaction_amount >= 150000 THEN 'HIGH'
            ELSE 'MEDIUM'
        END AS risk_level,
        CASE
            WHEN transaction_amount >= 300000 THEN 'Very high transaction amount (>= 300,000 INR)'
            WHEN transaction_amount >= 150000 THEN 'High-value outlier (>= 150,000 INR)'
            ELSE 'Large failed transaction'
        END AS flag_reason
    FROM SILVER.SILVER_TRANSACTIONS
    WHERE transaction_amount >= 150000
       OR (transaction_status = 'FAILED' AND transaction_amount >= 50000)
    """,
]


def main():
    with sf.get_connection() as conn:
        with conn.cursor() as cur:
            for i, sql in enumerate(SQL_STATEMENTS, 1):
                cur.execute(sql)
                print(f"[{i}/{len(SQL_STATEMENTS)}] OK")

            for table in [
                "BRONZE.BRONZE_TRANSACTIONS",
                "SILVER.SILVER_TRANSACTIONS",
                "GOLD.GOLD_DAILY_TRANSACTIONS",
                "GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY",
                "GOLD.GOLD_SUSPICIOUS_TRANSACTIONS",
            ]:
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                print(f"{table:<38} -> {cur.fetchone()[0]} rows")


if __name__ == "__main__":
    main()
