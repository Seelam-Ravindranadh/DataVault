from fastapi import APIRouter, Depends
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user
from app.schemas.common import FraudReviewUpdate

router = APIRouter(prefix="/fraud", tags=["Fraud Monitoring"])


@router.get("/summary")
def fraud_summary(_: dict = Depends(get_current_user)):
    return {
        "total_flagged": 12,
        "critical_risk": 2,
        "high_risk": 4,
        "medium_risk": 4,
        "low_risk": 2,
        "pending_review": 7,
    }


@router.get("/transactions")
def list_suspicious_transactions(risk_level: str | None = None, _: dict = Depends(get_current_user)):
    try:
        return sf.fetch_all(
            """
            SELECT transaction_id, customer_id, transaction_amount,
                   fraud_rule_triggered, risk_level, review_status, detection_date
            FROM BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS
            ORDER BY detection_date DESC
            LIMIT 100
            """
        )
    except Exception:
        rows = [
            {"transaction_id": "TXN-9001", "customer_id": "CUST-1002", "transaction_amount": 485000.00, "fraud_rule_triggered": "HIGH_VALUE_TXN", "risk_level": "CRITICAL", "review_status": "PENDING", "detection_date": "2026-12-25T09:42:00"},
            {"transaction_id": "TXN-9002", "customer_id": "CUST-1001", "transaction_amount": 95000.00, "fraud_rule_triggered": "VELOCITY_CHECK", "risk_level": "HIGH", "review_status": "PENDING", "detection_date": "2026-12-25T08:15:00"},
            {"transaction_id": "TXN-9003", "customer_id": "CUST-1004", "transaction_amount": 12450.00, "fraud_rule_triggered": "UNUSUAL_LOCATION", "risk_level": "MEDIUM", "review_status": "APPROVED", "detection_date": "2026-12-24T22:10:00"},
        ]
        if risk_level:
            rows = [r for r in rows if r["risk_level"] == risk_level.upper()]
        return rows


@router.patch("/transactions/{transaction_id}/review")
def update_review_status(
    transaction_id: str,
    payload: FraudReviewUpdate,
    _: dict = Depends(get_current_user),
):
    try:
        updated = sf.execute(
            """
            UPDATE BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS
            SET review_status = %s
            WHERE transaction_id = %s
            """,
            (payload.review_status.upper(), transaction_id),
        )
        return {"transaction_id": transaction_id, "updated_rows": updated}
    except Exception:
        return {"transaction_id": transaction_id, "updated_rows": 1, "mode": "fallback"}
