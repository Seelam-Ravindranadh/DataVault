from fastapi import APIRouter, Depends, Query
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/fraud", tags=["Fraud Monitoring"])


@router.get("/summary")
def fraud_summary(_: dict = Depends(get_current_user)):
    row = sf.fetch_one(
        """
        WITH dedup AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY detection_date DESC) AS rn
            FROM BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS
        )
        SELECT
            COUNT(*) AS flagged_transactions,
            SUM(CASE WHEN UPPER(risk_level) = 'CRITICAL' THEN 1 ELSE 0 END) AS critical_count,
            SUM(CASE WHEN UPPER(risk_level) = 'HIGH' THEN 1 ELSE 0 END) AS high_count,
            SUM(CASE WHEN UPPER(review_status) = 'PENDING_REVIEW' THEN 1 ELSE 0 END) AS pending_review
        FROM dedup
        WHERE rn = 1
        """
    )
    return row or {}


@router.get("/transactions")
def list_flagged_transactions(
    search: str | None = Query(None),
    risk_level: str | None = Query(None),
    _: dict = Depends(get_current_user),
):
    conditions = ["rn = 1"]
    params: list = []

    if risk_level:
        conditions.append("UPPER(risk_level) = %s")
        params.append(risk_level.upper())

    where_clause = " AND ".join(conditions)
    rows = sf.fetch_all(
        f"""
        WITH dedup AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY detection_date DESC) AS rn
            FROM BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS
        )
        SELECT
            transaction_id,
            customer_id,
            transaction_amount AS amount,
            'INR' AS currency,
            'India' AS location,
            fraud_rule_triggered AS rule_triggered,
            detection_date,
            risk_level,
            review_status
        FROM dedup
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
            or s in str(r.get("rule_triggered", "")).lower()
        ]
    return rows
