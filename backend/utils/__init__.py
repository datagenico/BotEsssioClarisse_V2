"""
Módulo de inicialización para utils
"""

from .security import SecurityValidator, SecurityHeaders
from .sessions import create_session, get_session, delete_session, list_sessions, SESSIONS


def is_valid_agent(agent: str) -> bool:
    """
    Verifica si un agente es válido.
    
    Args:
        agent: Nombre del agente
        
    Returns:
        True si es válido, False en caso contrario
    """
    return agent in SecurityValidator.VALID_AGENTS


__all__ = [
    'SecurityValidator',
    'SecurityHeaders',
    'create_session',
    'get_session',
    'delete_session',
    'list_sessions',
    'is_valid_agent',
    'SESSIONS',
]
