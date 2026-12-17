from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from app.database.connection import engine

router = APIRouter(tags=["health"])

@router.get("/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected", "service": "PROVEEDOR RISK AI API"}
    except Exception:
        return {"status": "degraded", "database": "unavailable", "service": "PROVEEDOR RISK AI API"}

@router.get("/health/live")
def liveness():
    return {"status": "alive", "service": "PROVEEDOR RISK AI API"}

@router.get("/health/ready")
def readiness():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail={"status": "not_ready", "database": "unavailable"})
