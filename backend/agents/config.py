"""
Configuración de los agentes de IA
Define personalidades y comportamientos
"""
import os

class AgentConfig:
    """Configuración base para un agente"""
    
    def __init__(self, name: str, assistant_id: str, welcome_message: str):
        self.name = name
        self.assistant_id = assistant_id
        self.welcome_message = welcome_message
    
    def get_welcome_message(self) -> str:
        """Obtener mensaje de bienvenida"""
        return self.welcome_message

# Configuración de Esssio
ESSSIO_CONFIG = AgentConfig(
    name="Esssio",
    assistant_id=os.getenv("ASSISTANT_ID_ESSSIO", "asst_default"),
    welcome_message="¡Ey! Soy Esssio. Dime las cosas al chile y nos vamos a entender perfecto. ¿Qué llevas? 😏"
)

# Configuración de Clarissse
CLARISSSE_CONFIG = AgentConfig(
    name="Clarissse",
    assistant_id=os.getenv("ASSISTANT_ID_CLARISSSE", "asst_default"),
    welcome_message="Buenos días. Soy Clarissse. Trátame bonito y juntas crearemos algo hermoso. ¿En qué te puedo ayudar? 💫"
)

import os
