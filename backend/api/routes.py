"""
Rutas de API para endpoints específicos
"""

from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/status")
async def api_status():
    """Estado de la API"""
    return {"status": "ok"}
