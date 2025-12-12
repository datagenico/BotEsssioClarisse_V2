# -*- coding: utf-8 -*-
"""
API REST para los agentes de IA
Punto de entrada del servidor FastAPI
Con seguridad reforzada
"""
import sys
import os
import logging

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import uuid
from datetime import datetime

# Configurar logging de seguridad
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("[STARTUP] Iniciando main.py", file=sys.stderr)
sys.stderr.flush()

# ============= PYDANTIC MODELS =============

class SelectAgentRequest(BaseModel):
    """Solicitud para seleccionar un agente"""
    agent: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Nombre del agente: Esssio o Clarissse"
    )
    
    @field_validator('agent')
    @classmethod
    def validate_agent_format(cls, v):
        """Validar formato del nombre del agente"""
        if not v.strip():
            raise ValueError("Agent name cannot be empty")
        return v.strip()

class SelectAgentResponse(BaseModel):
    """Respuesta al seleccionar un agente"""
    session_id: str
    agent: str
    welcome_message: str

class MessageRequest(BaseModel):
    """Solicitud para enviar un mensaje"""
    session_id: str = Field(..., min_length=36, max_length=36)
    message: str = Field(..., min_length=1, max_length=5000)
    
    @field_validator('message')
    @classmethod
    def validate_message_content(cls, v):
        """Validar contenido del mensaje"""
        if not v.strip():
            raise ValueError("Message cannot be empty")
        return v.strip()

class MessageResponse(BaseModel):
    """Respuesta del agente"""
    response: str

class HealthResponse(BaseModel):
    """Respuesta del health check"""
    status: str
    timestamp: str

# ============= IMPORT AGENTS Y SECURITY =============

from agents.config import ESSSIO_CONFIG, CLARISSSE_CONFIG
from agents.common import process_message_chainlit, client
from utils import (
    create_session, 
    get_session, 
    is_valid_agent,
    SecurityValidator,
    SecurityHeaders,
)

# ============= FASTAPI APP =============

app = FastAPI(
    title="Webhook MCP API",
    description="API REST para agentes de IA (Esssio y Clarissse) - SEGURO",
    version="1.0.0",
    docs_url="/api/docs",  # Cambiar ruta de documentación
    redoc_url="/api/redoc",
)

# CORS middleware - Más restrictivo para producción
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Limitar métodos HTTP
    allow_headers=["Content-Type", "Authorization"],  # Limitar headers
)

# Agregar headers de seguridad
@app.middleware("http")
async def add_security_headers(request, call_next):
    """Middleware para agregar headers de seguridad"""
    response = await call_next(request)
    
    # Agregar headers de seguridad
    security_headers = SecurityHeaders.get_security_headers()
    for header, value in security_headers.items():
        response.headers[header] = value
    
    return response

print("[STARTUP] CORS configurado con restricciones", file=sys.stderr)
sys.stderr.flush()

# ============= ENDPOINTS =============

@app.get("/api/health", response_model=HealthResponse)
async def health():
    """Verificar que el servidor está activo"""
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/select-agent", response_model=SelectAgentResponse)
async def select_agent(request: SelectAgentRequest):
    """Selecciona un agente e inicializa una sesión"""
    try:
        agent = request.agent
        
        # Validar agente con SecurityValidator
        agent = SecurityValidator.validate_agent(agent)
        logger.info(f"[API] Agente seleccionado: {agent}")
        
        # Obtener configuración
        config = ESSSIO_CONFIG if agent == 'Esssio' else CLARISSSE_CONFIG
        assistant_id = config.assistant_id
        
        # Crear thread
        thread = client.beta.threads.create()
        session_id = str(uuid.uuid4())
        
        # Guardar sesión
        create_session(session_id, agent, thread.id, assistant_id, config)
        logger.info(f"[API] Sesión creada: {session_id}")
        
        # Obtener mensaje de bienvenida
        welcome_msg = config.get_welcome_message()
        
        return {
            'session_id': session_id,
            'agent': agent,
            'welcome_message': welcome_msg,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[ERROR select-agent] {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al seleccionar agente"
        )

@app.post("/api/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """Procesa un mensaje del usuario"""
    try:
        session_id = request.session_id
        message = request.message
        
        # Validar session_id
        session_id = SecurityValidator.validate_session_id(session_id)
        
        # Validar y sanitizar mensaje
        message = SecurityValidator.validate_message(message)
        
        # Obtener sesión
        session = get_session(session_id)
        if not session:
            logger.warning(f"[API] Sesión no encontrada: {session_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesión no válida o expirada"
            )
        
        logger.info(f"[API] Procesando mensaje en sesión {session_id}")
        
        response = await process_message_chainlit(
            session['thread_id'],
            message,
            session['assistant_id']
        )
        
        return {
            'response': response,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[ERROR chat] {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al procesar mensaje"
        )

# Iniciar servidor
if __name__ == "__main__":
    print("[STARTUP] Iniciando Uvicorn en 0.0.0.0:8000 (MODO SEGURO)", file=sys.stderr)
    sys.stderr.flush()
    
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

