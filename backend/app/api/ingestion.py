import subprocess
import sys
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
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


@router.get("/status")
def ingestion_status(_: dict = Depends(get_current_user)):
    row = sf.fetch_one(
        """
        SELECT * FROM BANKING_DW.AUDIT.DATA_INGESTION_LOG
        ORDER BY start_time DESC
        LIMIT 1
        """
    )
    if not row:
        return {"status": "IDLE", "last_run": None}
    return {
        "status": row.get("status", "UNKNOWN"),
        "last_run": row.get("start_time"),
        "details": row,
    }


@router.post("/start")
def start_ingestion(_: dict = Depends(get_current_user)):
    """Trigger a local Medallion refresh & log an ingestion batch."""
    script_path = (
        Path(__file__).resolve().parents[3]
        / "data_pipeline"
        / "transformations"
        / "run_medallion.py"
    )
    if not script_path.exists():
        raise HTTPException(status_code=404, detail=f"Script not found: {script_path}")

    result = subprocess.run(
        [sys.executable, str(script_path)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        raise HTTPException(status_code=500, detail=result.stderr or result.stdout)

    return {"status": "COMPLETED", "output": result.stdout.strip()}
