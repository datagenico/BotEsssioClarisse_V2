"""
Módulo de gestión de sesiones
Almacenamiento en memoria de sesiones activas
"""

from typing import Dict, Any, Optional
import uuid

# Almacenamiento en memoria (en producción usar Redis o DB)
SESSIONS: Dict[str, Dict[str, Any]] = {}


def create_session(
    session_id: str,
    agent: str,
    thread_id: str,
    assistant_id: str,
    config: Any
) -> Dict[str, Any]:
    """
    Crea una nueva sesión.
    
    Args:
        session_id: ID de la sesión
        agent: Nombre del agente
        thread_id: ID del thread de OpenAI
        assistant_id: ID del assistant
        config: Configuración del agente
        
    Returns:
        Datos de la sesión creada
    """
    session = {
        'session_id': session_id,
        'agent': agent,
        'thread_id': thread_id,
        'assistant_id': assistant_id,
        'config': config,
        'created_at': __import__('time').time(),
    }
    SESSIONS[session_id] = session
    return session


def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    """
    Obtiene una sesión existente.
    
    Args:
        session_id: ID de la sesión
        
    Returns:
        Datos de la sesión o None si no existe
    """
    return SESSIONS.get(session_id)


def delete_session(session_id: str) -> bool:
    """
    Elimina una sesión.
    
    Args:
        session_id: ID de la sesión
        
    Returns:
        True si se eliminó, False si no existía
    """
    if session_id in SESSIONS:
        del SESSIONS[session_id]
        return True
    return False


def list_sessions() -> list:
    """
    Lista todas las sesiones activas.
    
    Returns:
        Lista de IDs de sesión
    """
    return list(SESSIONS.keys())
