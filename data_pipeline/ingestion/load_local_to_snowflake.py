import os
import sys

ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
TRANSACTIONS_CSV = os.path.join(ROOT_DIR, "data_pipeline", "output", "transactions.csv").replace("\\", "/")
CUSTOMERS_CSV = os.path.join(ROOT_DIR, "data_pipeline", "output", "customers.csv").replace("\\", "/")

# Switch into backend/ so pydantic_settings loads backend/.env
os.chdir(BACKEND_DIR)
sys.path.insert(0, BACKEND_DIR)

from app.connectors.snowflake_connector import sf


def main():
    with sf.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("USE DATABASE BANKING_DW")
            cur.execute("USE SCHEMA RAW")

            cur.execute("""
                CREATE OR REPLACE FILE FORMAT RAW.CSV_FORMAT
                    TYPE = 'CSV'
                    SKIP_HEADER = 1
                    FIELD_OPTIONALLY_ENCLOSED_BY = '"'
                    NULL_IF = ('', 'NULL', 'null')
            """)

            cur.execute("CREATE OR REPLACE STAGE RAW.LOCAL_INTERNAL_STAGE FILE_FORMAT = RAW.CSV_FORMAT")

            print(f"Uploading {TRANSACTIONS_CSV} ...")
            cur.execute(f"PUT 'file://{TRANSACTIONS_CSV}' @RAW.LOCAL_INTERNAL_STAGE/transactions/ AUTO_COMPRESS=TRUE OVERWRITE=TRUE")

            print(f"Uploading {CUSTOMERS_CSV} ...")
            cur.execute(f"PUT 'file://{CUSTOMERS_CSV}' @RAW.LOCAL_INTERNAL_STAGE/customers/ AUTO_COMPRESS=TRUE OVERWRITE=TRUE")

            cur.execute("""
                COPY INTO RAW.RAW_TRANSACTIONS (
                    transaction_id, customer_id, account_id, transaction_date,
                    transaction_type, payment_channel, transaction_amount,
                    currency, transaction_status, source_system
                )
                FROM @RAW.LOCAL_INTERNAL_STAGE/transactions/
                FILE_FORMAT = (FORMAT_NAME = RAW.CSV_FORMAT)
                ON_ERROR = 'CONTINUE'
            """)

            cur.execute("""
                COPY INTO RAW.RAW_CUSTOMERS (
                    customer_id, customer_name, account_type, account_status
                )
                FROM @RAW.LOCAL_INTERNAL_STAGE/customers/
                FILE_FORMAT = (FORMAT_NAME = RAW.CSV_FORMAT)
                ON_ERROR = 'CONTINUE'
            """)

            cur.execute("SELECT COUNT(*) FROM RAW.RAW_TRANSACTIONS")
            txn_count = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM RAW.RAW_CUSTOMERS")
            cust_count = cur.fetchone()[0]

            print(f"Loaded RAW.RAW_TRANSACTIONS -> {txn_count} rows")
            print(f"Loaded RAW.RAW_CUSTOMERS    -> {cust_count} rows")


if __name__ == "__main__":
    main()
