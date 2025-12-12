# -*- coding: utf-8 -*-
"""
Utilidades compartidas del backend
"""
from typing import Dict, Any

# Almacenar sesiones de usuario en memoria
user_sessions: Dict[str, Any] = {}

def create_session(session_id: str, agent: str, thread_id: str, assistant_id: str, config: Any) -> None:
    """Crea una nueva sesión de usuario"""
    user_sessions[session_id] = {
        'agent': agent,
        'thread_id': thread_id,
        'assistant_id': assistant_id,
        'config': config,
    }

def get_session(session_id: str) -> Dict[str, Any] | None:
    """Obtiene una sesión existente"""
    return user_sessions.get(session_id)

def is_valid_agent(agent: str) -> bool:
    """Valida que el agente sea válido"""
    return agent in ['Esssio', 'Clarissse']
