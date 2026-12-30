from fastapi import APIRouter, Depends
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
def get_notifications(_: dict = Depends(get_current_user)):
    fraud_alerts = sf.fetch_all(
        """
        WITH dedup AS (
            SELECT *,
                   ROW_NUMBER() OVER (PARTITION BY transaction_id ORDER BY detection_date DESC) AS rn
            FROM BANKING_DW.GOLD.GOLD_SUSPICIOUS_TRANSACTIONS
            WHERE UPPER(risk_level) = 'CRITICAL'
              AND UPPER(review_status) = 'PENDING_REVIEW'
        )
        SELECT
            transaction_id AS id,
            'FRAUD' AS type,
            'CRITICAL' AS severity,
            CONCAT('Critical transaction: ', transaction_id) AS title,
            CONCAT('₹', TO_VARCHAR(transaction_amount, '999,999,999.00'), ' — ', fraud_rule_triggered) AS message,
            detection_date AS created_at
        FROM dedup
        WHERE rn = 1
        ORDER BY detection_date DESC
        LIMIT 10
        """
    )

    pipeline_failures = sf.fetch_all(
        """
        SELECT
            execution_id AS id,
            'PIPELINE' AS type,
            'FAILED' AS severity,
            CONCAT('Pipeline failed: ', execution_id) AS title,
            COALESCE(error_message, 'Unknown pipeline error') AS message,
            start_time AS created_at
        FROM BANKING_DW.AUDIT.PIPELINE_EXECUTION_LOG
        WHERE UPPER(status) = 'FAILED'
        ORDER BY start_time DESC
        LIMIT 5
        """
    )

    items = sorted(
        [*fraud_alerts, *pipeline_failures],
        key=lambda x: str(x.get("created_at") or ""),
        reverse=True,
    )
    return {"count": len(items), "items": items}
