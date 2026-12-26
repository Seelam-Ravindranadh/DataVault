from fastapi import APIRouter, Depends, HTTPException, Query
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("")
def list_transactions(
    status: str | None = None,
    channel: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _: dict = Depends(get_current_user),
):
    conditions = ["1=1"]
    params: list = []

    if status:
        conditions.append("transaction_status = %s")
        params.append(status.upper())
    if channel:
        conditions.append("payment_channel = %s")
        params.append(channel.upper())

    where_clause = " AND ".join(conditions)
    offset = (page - 1) * page_size

    count_row = sf.fetch_one(
        f"SELECT COUNT(*) AS cnt FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS WHERE {where_clause}",
        tuple(params),
    ) or {"cnt": 0}

    rows = sf.fetch_all(
        f"""
        SELECT
            transaction_id, customer_id,
            CONCAT('XXXX-', RIGHT(account_id, 4)) AS masked_account,
            transaction_date, transaction_type, payment_channel,
            transaction_amount, currency, transaction_status, source_system
        FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS
        WHERE {where_clause}
        ORDER BY transaction_date DESC
        LIMIT %s OFFSET %s
        """,
        tuple(params + [page_size, offset]),
    )
    return {
        "items": rows,
        "page": page,
        "page_size": page_size,
        "total": count_row["cnt"],
    }


@router.get("/{transaction_id}")
def get_transaction(transaction_id: str, _: dict = Depends(get_current_user)):
    row = sf.fetch_one(
        "SELECT * FROM BANKING_DW.SILVER.SILVER_TRANSACTIONS WHERE transaction_id = %s",
        (transaction_id,),
    )
    if not row:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return row

