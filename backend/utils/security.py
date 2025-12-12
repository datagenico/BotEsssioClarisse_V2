# -*- coding: utf-8 -*-
"""
Módulo de seguridad para el backend
Incluye validación, sanitización y protecciones contra ataques comunes
"""
import re
from typing import Any
import html
from fastapi import HTTPException, status

# Expresiones regulares para validación
AGENT_PATTERN = re.compile(r'^[A-Za-z\u00C0-\u00FC]+$')  # Solo letras (incluyendo acentos)
MESSAGE_PATTERN = re.compile(r'^[\w\s\.\,\!\?\(\)\-\u00C0-\u00FC]+$')  # Texto seguro
SESSION_ID_PATTERN = re.compile(r'^[a-f0-9\-]{36}$')  # UUID format

class SecurityValidator:
    """Validador de seguridad centralizado"""
    
    @staticmethod
    def validate_agent(agent: str, max_length: int = 50) -> str:
        """
        Valida que el nombre del agente sea seguro
        
        Args:
            agent: Nombre del agente
            max_length: Longitud máxima permitida
            
        Returns:
            Agent name validated
            
        Raises:
            HTTPException: Si la validación falla
        """
        if not agent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Agent name cannot be empty"
            )
        
        if len(agent) > max_length:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Agent name exceeds maximum length of {max_length}"
            )
        
        if not AGENT_PATTERN.match(agent):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Agent name contains invalid characters"
            )
        
        # Validar que sea un agente conocido
        valid_agents = ['Esssio', 'Clarissse']
        if agent not in valid_agents:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid agent. Must be one of: {', '.join(valid_agents)}"
            )
        
        return agent.strip()
    
    @staticmethod
    def validate_message(message: str, min_length: int = 1, max_length: int = 5000) -> str:
        """
        Valida y sanitiza mensajes del usuario
        
        Args:
            message: Mensaje del usuario
            min_length: Longitud mínima
            max_length: Longitud máxima
            
        Returns:
            Sanitized message
            
        Raises:
            HTTPException: Si la validación falla
        """
        if not message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Message cannot be empty"
            )
        
        message = message.strip()
        
        if len(message) < min_length:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Message must be at least {min_length} character(s)"
            )
        
        if len(message) > max_length:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Message exceeds maximum length of {max_length}"
            )
        
        # Sanitizar HTML
        message = html.escape(message)
        
        # Remover caracteres de control
        message = ''.join(char for char in message if ord(char) >= 32 or char in '\n\t')
        
        return message
    
    @staticmethod
    def validate_session_id(session_id: str) -> str:
        """
        Valida el formato de session_id
        
        Args:
            session_id: ID de sesión
            
        Returns:
            Validated session_id
            
        Raises:
            HTTPException: Si la validación falla
        """
        if not session_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session ID is required"
            )
        
        if not SESSION_ID_PATTERN.match(session_id):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid session ID format"
            )
        
        return session_id


class SecurityHeaders:
    """Headers de seguridad HTTP"""
    
    @staticmethod
    def get_security_headers() -> dict:
        """
        Retorna headers de seguridad recomendados
        
        Returns:
            Dictionary with security headers
        """
        return {
            # Prevenir clickjacking
            "X-Frame-Options": "DENY",
            # Prevenir MIME type sniffing
            "X-Content-Type-Options": "nosniff",
            # Protección XSS
            "X-XSS-Protection": "1; mode=block",
            # Referrer Policy
            "Referrer-Policy": "strict-origin-when-cross-origin",
            # Feature Policy / Permissions Policy
            "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
            # Prevent caching of sensitive data
            "Cache-Control": "no-store, no-cache, must-revalidate, proxy-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
        }


def sanitize_string(value: str, max_length: int = 1000) -> str:
    """
    Sanitiza strings para evitar inyecciones
    
    Args:
        value: String a sanitizar
        max_length: Longitud máxima
        
    Returns:
        Sanitized string
    """
    if not isinstance(value, str):
        return ""
    
    # Limitar longitud
    value = value[:max_length]
    
    # Escapar HTML
    value = html.escape(value)
    
    return value.strip()


def validate_input_length(value: Any, max_length: int) -> None:
    """
    Valida que un input no exceda la longitud máxima
    
    Args:
        value: Valor a validar
        max_length: Longitud máxima permitida
        
    Raises:
        HTTPException: Si excede la longitud
    """
    if isinstance(value, str) and len(value) > max_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Input exceeds maximum length of {max_length}"
        )
