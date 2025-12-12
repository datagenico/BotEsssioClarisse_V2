# -*- coding: utf-8 -*-
"""
Módulo de API REST
Contiene esquemas (Pydantic models) y rutas
"""
from .schemas import (
    SelectAgentRequest,
    SelectAgentResponse,
    MessageRequest,
    MessageResponse,
    HealthResponse,
)
from .routes import router

__all__ = [
    'router',
    'SelectAgentRequest',
    'SelectAgentResponse',
    'MessageRequest',
    'MessageResponse',
    'HealthResponse',
]
