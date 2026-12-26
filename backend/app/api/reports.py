from fastapi import APIRouter, Depends, Query
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/daily")
def daily_report(
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
    _: dict = Depends(get_current_user),
):
    conditions = ["1=1"]
    params: list = []
    if start_date:
        conditions.append("transaction_date >= %s")
        params.append(start_date)
    if end_date:
        conditions.append("transaction_date <= %s")
        params.append(end_date)
    where_clause = " AND ".join(conditions)
    return sf.fetch_all(
        f"""
        SELECT transaction_date, total_transactions, total_amount, failed_transactions
        FROM BANKING_DW.GOLD.GOLD_DAILY_TRANSACTIONS
        WHERE {where_clause}
        ORDER BY transaction_date DESC
        """,
        tuple(params) if params else None,
    )


@router.get("/monthly")
def monthly_report(
    start_date: str | None = Query(None),
    end_date: str | None = Query(None),
    _: dict = Depends(get_current_user),
):
    return sf.fetch_all(
        """
        SELECT
            TO_CHAR(transaction_date, 'YYYY-MM') AS month,
            SUM(total_transactions) AS total_transactions,
            SUM(total_amount) AS total_amount,
            SUM(failed_transactions) AS failed_transactions
        FROM BANKING_DW.GOLD.GOLD_DAILY_TRANSACTIONS
        GROUP BY month
        ORDER BY month DESC
        """
    )


@router.get("/customer-transactions")
def customer_transactions_report(
    customer_id: str | None = Query(None),
    _: dict = Depends(get_current_user),
):
    if customer_id:
        return sf.fetch_all(
            """
            SELECT transaction_id, customer_id, transaction_date, payment_channel,
                   transaction_amount, transaction_status
            FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS
            WHERE customer_id = %s
            ORDER BY transaction_date DESC
            """,
            (customer_id,),
        )
    return sf.fetch_all(
        """
        SELECT transaction_id, customer_id, transaction_date, payment_channel,
               transaction_amount, transaction_status
        FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS
        ORDER BY transaction_date DESC
        LIMIT 100
        """
    )


@router.get("/failures")
def failure_report(_: dict = Depends(get_current_user)):
    return sf.fetch_all(
        """
        SELECT transaction_id, customer_id, transaction_date, payment_channel,
               transaction_amount, source_system
        FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS
        WHERE transaction_status = 'FAILED'
        ORDER BY transaction_date DESC
        """
    )
