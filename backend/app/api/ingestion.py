from fastapi import APIRouter, Depends
from app.connectors.snowflake_connector import sf
from app.dependencies import get_current_user

router = APIRouter(prefix="/ingestion", tags=["Data Ingestion"])


@router.get("/history")
def ingestion_history(_: dict = Depends(get_current_user)):
    return sf.fetch_all(
        """
        SELECT * FROM BANKING_DW.AUDIT.DATA_INGESTION_LOG
        ORDER BY start_time DESC
        LIMIT 50
        """
    )
