from fastapi import APIRouter, Depends, Query
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/fraud", tags=["Fraud Monitoring"])


@router.get("/summary")
def fraud_summary(_: dict = Depends(get_current_user)):
    row = sf.fetch_one(
        """
        SELECT
            COUNT(*) AS total_flagged,
            SUM(CASE WHEN UPPER(risk_level) = 'CRITICAL' THEN 1 ELSE 0 END) AS critical_count,
            SUM(CASE WHEN UPPER(risk_level) = 'HIGH' THEN 1 ELSE 0 END) AS high_count,
            SUM(CASE WHEN UPPER(risk_level) = 'MEDIUM' THEN 1 ELSE 0 END) AS medium_count,
            COALESCE(SUM(transaction_amount), 0) AS total_flagged_amount
        FROM BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS
        """
    )
    return row or {}


@router.get("/transactions")
def list_flagged_transactions(
    search: str | None = Query(None),
    risk_level: str | None = Query(None),
    _: dict = Depends(get_current_user),
):
    conditions = ["1=1"]
    params: list = []

    if risk_level:
        conditions.append("UPPER(risk_level) = %s")
        params.append(risk_level.upper())

    where_clause = " AND ".join(conditions)
    rows = sf.fetch_all(
        f"""
        SELECT
            transaction_id,
            customer_id,
            transaction_amount,
            fraud_rule_triggered,
            risk_level,
            review_status,
            detection_date
        FROM BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS
        WHERE {where_clause}
        ORDER BY detection_date DESC, transaction_amount DESC
        """,
        tuple(params) if params else None,
    )

    if search:
        s = search.lower()
        rows = [
            r for r in rows
            if s in str(r.get("transaction_id", "")).lower()
            or s in str(r.get("customer_id", "")).lower()
            or s in str(r.get("fraud_rule_triggered", "")).lower()
        ]
    return rows
