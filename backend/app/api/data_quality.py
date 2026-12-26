from fastapi import APIRouter, Depends
from app.dependencies import get_current_user

router = APIRouter(prefix="/data-quality", tags=["Data Quality"])


@router.get("/summary")
def data_quality_summary(_: dict = Depends(get_current_user)):
    return {
        "duplicate_records": 14,
        "null_values": 7,
        "invalid_transactions": 5,
        "missing_customer_records": 2,
        "reconciliation_mismatches": 1,
        "validation_success_rate": 98.6,
    }


@router.get("/issues")
def data_quality_issues(_: dict = Depends(get_current_user)):
    return [
        {"issue_id": "DQ-001", "table_name": "BRONZE_TRANSACTIONS", "rule_name": "UNIQUE_TXN_ID", "records_affected": 14, "severity": "MEDIUM", "detected_at": "2026-12-25T10:15:00"},
        {"issue_id": "DQ-002", "table_name": "BRONZE_TRANSACTIONS", "rule_name": "NOT_NULL_AMOUNT", "records_affected": 7, "severity": "HIGH", "detected_at": "2026-12-25T10:16:00"},
        {"issue_id": "DQ-003", "table_name": "SILVER_TRANSACTIONS", "rule_name": "VALID_CUSTOMER_REF", "records_affected": 2, "severity": "HIGH", "detected_at": "2026-12-25T10:18:00"},
    ]
