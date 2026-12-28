from fastapi import APIRouter, Depends
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_summary(_: dict = Depends(get_current_user)):
    row = sf.fetch_one(
        """
        SELECT
            COUNT(*) AS total_transactions,
            SUM(CASE WHEN transaction_status = 'SUCCESS' THEN 1 ELSE 0 END) AS successful_transactions,
            SUM(CASE WHEN transaction_status = 'FAILED' THEN 1 ELSE 0 END) AS failed_transactions,
            SUM(CASE WHEN transaction_status = 'PENDING' THEN 1 ELSE 0 END) AS pending_transactions,
            COALESCE(SUM(transaction_amount), 0) AS total_transaction_amount,
            COALESCE(AVG(transaction_amount), 0) AS average_transaction_value
        FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS
        """
    )
    return row or {}


@router.get("/transaction-trends")
def get_transaction_trends(_: dict = Depends(get_current_user)):
    return sf.fetch_all(
        """
        SELECT
            TO_CHAR(transaction_date, 'YYYY-MM-DD') AS date,
            total_transactions AS count,
            total_amount,
            failed_transactions
        FROM BANKING_DW.GOLD.GOLD_DAILY_TRANSACTIONS
        ORDER BY transaction_date ASC
        """
    )


@router.get("/payment-channel-summary")
def get_payment_channel_summary(_: dict = Depends(get_current_user)):
    return sf.fetch_all(
        """
        SELECT
            payment_channel AS channel,
            total_transactions AS count,
            total_amount
        FROM BANKING_DW.GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY
        ORDER BY total_amount DESC
        """
    )
