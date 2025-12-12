# -*- coding: utf-8 -*-
"""
Esquemas Pydantic para la API
"""
from pydantic import BaseModel, Field
from typing import Optional

class SelectAgentRequest(BaseModel):
    """Solicitud para seleccionar un agente"""
    agent: str = Field(..., description="Nombre del agente: Esssio o Clarissse")

class SelectAgentResponse(BaseModel):
    """Respuesta al seleccionar un agente"""
    session_id: str
    agent: str
    welcome_message: str

class MessageRequest(BaseModel):
    """Solicitud para enviar un mensaje"""
    session_id: str
    message: str = Field(..., min_length=1, max_length=5000)

class MessageResponse(BaseModel):
    """Respuesta del agente"""
    response: str

class HealthResponse(BaseModel):
    """Respuesta del health check"""
    status: str
    timestamp: Optional[str] = None
