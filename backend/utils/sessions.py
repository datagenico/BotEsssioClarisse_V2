"""
Módulo de gestión de sesiones
Almacenamiento en memoria de sesiones activas
"""

from typing import Dict, Any, Optional
import os
import time

# Almacenamiento en memoria (en producción usar Redis o DB)
SESSIONS: Dict[str, Dict[str, Any]] = {}

# TTL configurable para sesiones (segundos)
SESSION_TTL_SECONDS = int(os.getenv("SESSION_TTL_SECONDS", "3600"))


def _purge_expired_sessions() -> None:
    """Elimina sesiones expiradas para evitar fuga de memoria."""
    now = time.time()
    expired = [sid for sid, data in SESSIONS.items() if data.get("expires_at", now) <= now]
    for sid in expired:
        del SESSIONS[sid]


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
    _purge_expired_sessions()

    session = {
        'session_id': session_id,
        'agent': agent,
        'thread_id': thread_id,
        'assistant_id': assistant_id,
        'config': config,
        'created_at': time.time(),
        'expires_at': time.time() + SESSION_TTL_SECONDS,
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
    _purge_expired_sessions()
    session = SESSIONS.get(session_id)
    if not session:
        return None

    if session.get('expires_at') and session['expires_at'] <= time.time():
        del SESSIONS[session_id]
        return None

    return session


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
    _purge_expired_sessions()
    return list(SESSIONS.keys())
