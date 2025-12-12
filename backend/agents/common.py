"""
Módulo compartido con lógica común para ambos agentes.
Contiene funciones reutilizables: OpenAI API calls, tool handling, etc.
"""

import os
import time
import json
import asyncio
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
import aiohttp

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Global configuration
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")


async def get_initial_agent_message(thread_id: str, assistant_id: str) -> str:
    """
    Obtiene el primer mensaje del asistente basado en su prompt.
    El asistente inicia la conversación según sus instrucciones en OpenAI Platform.
    
    Args:
        thread_id: ID del thread
        assistant_id: ID del assistant
        
    Returns:
        Primer mensaje del asistente
    """
    try:
        # Crear un run vacío para que el asistente inicie la conversación
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant_id
        )
        
        # Esperar a que se complete
        completed_run = await wait_for_run_completion(thread_id, run.id)
        
        # Obtener mensajes
        messages = client.beta.threads.messages.list(thread_id=thread_id)
        
        # Obtener última respuesta del assistant
        for msg in messages.data:
            if msg.role == "assistant":
                if msg.content and len(msg.content) > 0:
                    text_obj = msg.content[0].text
                    return text_obj.value if hasattr(text_obj, 'value') else str(text_obj)
        
        return "Estoy listo para conversar contigo"
        
    except Exception as e:
        raise Exception(f"Error getting initial agent message: {str(e)}")


async def wait_for_run_completion(thread_id: str, run_id: str, max_wait: int = 60) -> Any:
    """
    Espera a que un Run de OpenAI se complete.
    
    Args:
        thread_id: ID del thread
        run_id: ID del run
        max_wait: Tiempo máximo de espera en segundos
        
    Returns:
        El objeto run completado
    """
    start_time = time.time()
    while time.time() - start_time < max_wait:
        run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run_id)
        status = run.status
        if status == "completed":
            return run
        elif status == "requires_action":
            return run
        elif status in ["failed", "cancelled", "expired"]:
            raise Exception(f"Run ended with status: {status}")
        await asyncio.sleep(1)
    raise Exception("Timeout waiting for run completion")


async def process_message_chainlit(
    thread_id: str,
    assistant_id: str,
    message: str,
    agent_name: str,
    config: Any
) -> str:
    """
    Procesa un mensaje del usuario usando OpenAI Assistants API.
    
    Args:
        thread_id: ID del thread
        assistant_id: ID del assistant
        message: Mensaje del usuario
        agent_name: Nombre del agente
        config: Configuración del agente
        
    Returns:
        Respuesta del agente
    """
    try:
        # Agregar mensaje al thread
        client.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=message
        )
        
        # Crear run
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant_id
        )
        
        # Esperar a que se complete
        completed_run = await wait_for_run_completion(thread_id, run.id)
        
        # Obtener mensajes
        messages = client.beta.threads.messages.list(thread_id=thread_id)
        
        # Obtener última respuesta del assistant
        for msg in messages.data:
            if msg.role == "assistant":
                if msg.content and len(msg.content) > 0:
                    # msg.content[0].text es un objeto Text, extraer el valor string
                    text_obj = msg.content[0].text
                    return text_obj.value if hasattr(text_obj, 'value') else str(text_obj)
        
        return "No response from assistant"
        
    except Exception as e:
        raise Exception(f"Error processing message: {str(e)}")


async def get_all_conversation_messages(thread_id: str) -> list:
    """
    Obtiene todos los mensajes de una conversación.
    
    Args:
        thread_id: ID del thread
        
    Returns:
        Lista de mensajes formateados
    """
    try:
        messages = client.beta.threads.messages.list(thread_id=thread_id)
        conversation = []
        
        # Los mensajes están en orden inverso, invertimos para cronología correcta
        for msg in reversed(messages.data):
            role = msg.role
            if msg.content and len(msg.content) > 0:
                text_obj = msg.content[0].text
                content = text_obj.value if hasattr(text_obj, 'value') else str(text_obj)
                conversation.append({
                    'role': role,
                    'content': content,
                    'timestamp': msg.created_at
                })
        
        return conversation
    except Exception as e:
        raise Exception(f"Error getting conversation messages: {str(e)}")


async def send_to_gohighlevel(user_data: Dict[str, str], thread_id: str = None) -> Dict[str, Any]:
    """
    Envía datos del usuario a GoHighLevel para crear/actualizar contacto.
    
    Args:
        user_data: Diccionario con 'nombre', 'email', 'telefono'
        thread_id: ID del thread para referencia
        
    Returns:
        Respuesta de GoHighLevel
    """
    try:
        ghl_webhook_url = os.getenv("GOHIGHLEVEL_WEBHOOK_URL")
        
        if not ghl_webhook_url:
            return {"status": "warning", "message": "GoHighLevel webhook not configured"}
        
        payload = {
            "firstName": user_data.get('nombre', '').split()[0] if user_data.get('nombre') else '',
            "lastName": ' '.join(user_data.get('nombre', '').split()[1:]) if user_data.get('nombre') else '',
            "email": user_data.get('email', ''),
            "phone": user_data.get('telefono', ''),
            "thread_id": thread_id,
            "source": "esssentia-chat-assistant"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(ghl_webhook_url, json=payload, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    return {"status": "success", "data": result}
                else:
                    error_text = await resp.text()
                    return {"status": "error", "message": f"HTTP {resp.status}", "detail": error_text}
    
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def send_conversation_report_email(
    user_data: Dict[str, str],
    conversation: list,
    agent_name: str,
    thread_id: str
) -> Dict[str, Any]:
    """
    Envía reporte detallado de la conversación a hola@esssentia.com.
    
    Args:
        user_data: Datos del usuario (nombre, email, telefono)
        conversation: Lista de mensajes de la conversación
        agent_name: Nombre del agente
        thread_id: ID del thread
        
    Returns:
        Estado del envío de email
    """
    try:
        # Para esto necesitarías un servicio de email como SendGrid, Mailgun, etc.
        # Por ahora retornamos un placeholder que puedes conectar a tu servicio
        
        email_service_url = os.getenv("EMAIL_SERVICE_WEBHOOK_URL")
        
        if not email_service_url:
            return {"status": "warning", "message": "Email service not configured"}
        
        # Construir el reporte
        conversation_text = "\n".join([
            f"[{msg['role'].upper()}]: {msg['content']}"
            for msg in conversation
        ])
        
        payload = {
            "to": "hola@esssentia.com",
            "subject": f"Reporte de Conversación - {agent_name} - {user_data.get('nombre', 'Usuario')}",
            "user_name": user_data.get('nombre', 'No especificado'),
            "user_email": user_data.get('email', 'No especificado'),
            "user_phone": user_data.get('telefono', 'No especificado'),
            "agent_name": agent_name,
            "thread_id": thread_id,
            "conversation": conversation_text,
            "message_count": len(conversation)
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(email_service_url, json=payload, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    return {"status": "success", "data": result}
                else:
                    error_text = await resp.text()
                    return {"status": "error", "message": f"HTTP {resp.status}", "detail": error_text}
    
    except Exception as e:
        return {"status": "error", "message": str(e)}


def handle_tool_call(tool_name: str, tool_input: Dict[str, Any]) -> str:
    """
    Maneja llamadas a herramientas desde el assistant.
    
    Args:
        tool_name: Nombre de la herramienta
        tool_input: Input para la herramienta
        
    Returns:
        Resultado de la herramienta
    """
    if tool_name == "send_to_make":
        return send_to_make(tool_input)
    else:
        return f"Unknown tool: {tool_name}"


def send_to_make(payload: Dict[str, Any]) -> str:
    """
    Envía datos a Make.com webhook.
    
    Args:
        payload: Datos a enviar
        
    Returns:
        Respuesta del webhook
    """
    if not MAKE_WEBHOOK_URL:
        return "Make.com webhook not configured"
    
    try:
        import requests
        response = requests.post(MAKE_WEBHOOK_URL, json=payload)
        return f"Webhook sent: {response.status_code}"
    except Exception as e:
        return f"Error sending webhook: {str(e)}"

async def extract_user_data_from_conversation(conversation: list) -> Dict[str, str]:
    """
    Extrae nombre, email y teléfono del historial de conversación usando GPT.
    
    Args:
        conversation: Lista de mensajes de la conversación
        
    Returns:
        Diccionario con 'nombre', 'email', 'telefono' extraídos
    """
    try:
        # Construir el texto de la conversación
        conversation_text = "\n".join([
            f"[{msg['role'].upper()}]: {msg['content']}"
            for msg in conversation
        ])
        
        # Usar GPT para extraer información estructurada
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Modelo económico para análisis
            messages=[
                {
                    "role": "system",
                    "content": """Eres un asistente que extrae información personal de conversaciones.
Tu tarea es encontrar y extraer:
1. NOMBRE: El nombre completo de la persona
2. EMAIL: La dirección de correo electrónico
3. TELEFONO: El número de teléfono

Responde ÚNICAMENTE en JSON con este formato:
{
    "nombre": "nombre extraído o vacio si no encontrado",
    "email": "email extraído o vacio si no encontrado",
    "telefono": "teléfono extraído o vacio si no encontrado"
}

Si no encuentras un campo, déjalo como string vacio ""."""
                },
                {
                    "role": "user",
                    "content": f"Extrae la información personal de esta conversación:\n\n{conversation_text}"
                }
            ],
            temperature=0
        )
        
        # Parsear la respuesta
        response_text = response.choices[0].message.content.strip()
        
        # Si la respuesta comienza y termina con json markers, extraerla
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        user_data = json.loads(response_text)
        
        # Validar que tenemos al menos algo
        if not any([user_data.get('nombre'), user_data.get('email'), user_data.get('telefono')]):
            return {"nombre": "", "email": "", "telefono": ""}
        
        return {
            "nombre": user_data.get('nombre', '').strip(),
            "email": user_data.get('email', '').strip(),
            "telefono": user_data.get('telefono', '').strip()
        }
        
    except Exception as e:
        # Si falla la extracción, retornar vacíos
        return {"nombre": "", "email": "", "telefono": ""}