from fastapi import APIRouter, Depends
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(_: dict = Depends(get_current_user)):
    query = """
        SELECT
            COUNT(*) AS total_transactions,
            COUNT_IF(transaction_status = 'SUCCESS') AS successful_transactions,
            COUNT_IF(transaction_status = 'FAILED') AS failed_transactions,
            COUNT_IF(transaction_status = 'PENDING') AS pending_transactions,
            COALESCE(SUM(transaction_amount), 0) AS total_amount,
            COALESCE(AVG(transaction_amount), 0) AS average_transaction_value
        FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS
    """
    row = sf.fetch_one(query) or {}
    suspicious = sf.fetch_one(
        "SELECT COUNT(*) AS suspicious_count FROM BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS"
    ) or {"suspicious_count": 0}
    row["suspicious_transactions"] = suspicious.get("suspicious_count", 0)
    return row


@router.get("/transaction-trends")
def get_transaction_trends(_: dict = Depends(get_current_user)):
    query = """
        SELECT transaction_date, total_transactions, total_amount, failed_transactions
        FROM BANKING_DW.GOLD.GOLD_DAILY_TRANSACTIONS
        ORDER BY transaction_date DESC
        LIMIT 30
    """
    return sf.fetch_all(query)


@router.get("/payment-channel-summary")
def get_payment_channel_summary(_: dict = Depends(get_current_user)):
    query = """
        SELECT payment_channel, total_transactions, total_amount
        FROM BANKING_DW.GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY
        ORDER BY total_amount DESC
    """
    return sf.fetch_all(query)

