from fastapi import APIRouter, Depends
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/pipeline", tags=["Pipeline Monitoring"])


@router.get("/history")
def pipeline_history(_: dict = Depends(get_current_user)):
    return sf.fetch_all(
        """
        SELECT * FROM BANKING_DW.AUDIT.PIPELINE_EXECUTION_LOG
        ORDER BY start_time DESC
        LIMIT 50
        """
    )
