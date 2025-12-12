"""
Configuración de los agentes: IDs, mensajes de bienvenida, y personalidades.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class AgentConfig:
    """Configuración base para un agente"""
    
    def __init__(self, name: str, assistant_id_env: str, fallback_env: str = "ASSISTANT_ID"):
        self.name = name
        self.assistant_id = os.getenv(assistant_id_env) or os.getenv(fallback_env)
        
        if not self.assistant_id:
            raise ValueError(f"Missing {assistant_id_env} or {fallback_env} in environment variables")
    
    def get_welcome_message(self) -> str:
        """Retorna el mensaje de bienvenida del agente"""
        raise NotImplementedError


class EsssioConfig(AgentConfig):
    """Configuración para Esssio - Directo y sarcástico"""
    
    def __init__(self):
        super().__init__("Esssio", "ASSISTANT_ID_ESSSIO")
    
    def get_welcome_message(self) -> str:
        return """¡Quiúbole, compa! 😄🔥
Bienvenido a la Forja. Aquí no venimos a saludar nomás… venimos a templar tu marca.

Pero antes de aventarnos al fuego sagrado:

¿Cómo te llamas, maestro?
(Para hablarte como se merece un futuro referente.)"""


class ClarisseConfig(AgentConfig):
    """Configuración para Clarissse - Refinada y empática"""
    
    def __init__(self):
        super().__init__("Clarissse", "ASSISTANT_ID_CLARISSSE")
    
    def get_welcome_message(self) -> str:
        return """¡Hola! Es un placer tenerte aquí. Estoy aquí para ayudarte de la manera más cálida y personalizada posible. ¿En qué puedo asistirte hoy?"""


# Instancias globales de configuración
ESSSIO_CONFIG = EsssioConfig()
CLARISSSE_CONFIG = ClarisseConfig()
