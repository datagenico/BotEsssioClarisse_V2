# -*- coding: utf-8 -*-
"""
Rutas de la API REST
"""
from fastapi import APIRouter, HTTPException
from .schemas import SelectAgentRequest, SelectAgentResponse, MessageRequest, MessageResponse, HealthResponse
from ..agents import ESSSIO_CONFIG, CLARISSSE_CONFIG, process_message_chainlit
from ..agents.common import client
import uuid
from datetime import datetime

router = APIRouter(prefix="/api", tags=["api"])

# Almacenar sesiones de usuario
user_sessions = {}

@router.get("/health", response_model=HealthResponse)
async def health():
    """Verificar que el servidor está activo"""
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat()
    }

@router.post("/select-agent", response_model=SelectAgentResponse)
async def select_agent(request: SelectAgentRequest):
    """Selecciona un agente y crea una sesión"""
    try:
        agent = request.agent
        print(f"[API] Agente seleccionado: {agent}")
        
        # Obtener configuración
        config = ESSSIO_CONFIG if agent == 'Esssio' else CLARISSSE_CONFIG
        assistant_id = config.assistant_id
        
        # Crear thread
        thread = client.beta.threads.create()
        session_id = str(uuid.uuid4())
        
        # Guardar sesión
        user_sessions[session_id] = {
            'agent': agent,
            'thread_id': thread.id,
            'assistant_id': assistant_id,
            'config': config,
        }
        
        print(f"[API] Sesión creada: {session_id}, thread: {thread.id}")
        
        # Obtener mensaje de bienvenida
        welcome_msg = config.get_welcome_message()
        
        return {
            'session_id': session_id,
            'agent': agent,
            'welcome_message': welcome_msg,
        }
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """Procesa un mensaje del usuario"""
    try:
        session_id = request.session_id
        message = request.message
        
        if not session_id or session_id not in user_sessions:
            raise HTTPException(status_code=400, detail="Sesión no válida")
        
        session = user_sessions[session_id]
        
        print(f"[API] Mensaje recibido: {message}")
        
        response = await process_message_chainlit(
            session['thread_id'],
            message,
            session['assistant_id']
        )
        
        return {
            'response': response,
        }
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
