"""
Módulo de seguridad
Validación y sanitización de inputs
"""

import re
import uuid
from typing import Optional


class SecurityValidator:
    """Validador de seguridad para inputs"""
    
    VALID_AGENTS = ["Esssio", "Clarissse"]
    MAX_MESSAGE_LENGTH = 5000
    
    @staticmethod
    def validate_agent(agent: str) -> str:
        """
        Valida que el nombre del agente sea válido.
        
        Args:
            agent: Nombre del agente
            
        Returns:
            Nombre del agente validado
            
        Raises:
            ValueError: Si el agente no es válido
        """
        agent = agent.strip()
        if agent not in SecurityValidator.VALID_AGENTS:
            raise ValueError(f"Invalid agent: {agent}")
        return agent
    
    @staticmethod
    def validate_session_id(session_id: str) -> str:
        """
        Valida que el session_id sea un UUID válido.
        
        Args:
            session_id: ID de sesión
            
        Returns:
            Session ID validado
            
        Raises:
            ValueError: Si no es un UUID válido
        """
        try:
            uuid.UUID(session_id)
            return session_id
        except ValueError:
            raise ValueError(f"Invalid session ID format: {session_id}")
    
    @staticmethod
    def validate_message(message: str) -> str:
        """
        Valida y sanitiza un mensaje.
        
        Args:
            message: Mensaje a validar
            
        Returns:
            Mensaje sanitizado
            
        Raises:
            ValueError: Si el mensaje es inválido
        """
        message = message.strip()
        
        if not message:
            raise ValueError("Message cannot be empty")
        
        if len(message) > SecurityValidator.MAX_MESSAGE_LENGTH:
            raise ValueError(f"Message too long (max {SecurityValidator.MAX_MESSAGE_LENGTH})")
        
        # Permitir caracteres alphanumericos, espacios, puntuación común
        if not re.match(r"^[\w\s\.\,\!\?\'\"-]+$", message, re.UNICODE):
            raise ValueError("Message contains invalid characters")
        
        return message


class SecurityHeaders:
    """Headers de seguridad HTTP"""
    
    @staticmethod
    def get_security_headers() -> dict:
        """Obtener headers de seguridad estándar"""
        return {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "Content-Security-Policy": "default-src 'self'",
        }
