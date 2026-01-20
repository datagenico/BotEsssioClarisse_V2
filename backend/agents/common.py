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
from openai import AsyncOpenAI
import aiohttp

# Locks por thread para evitar concurrencia de runs/mensajes
THREAD_LOCKS: Dict[str, asyncio.Lock] = {}

# Load environment variables
load_dotenv()

# Initialize OpenAI async client
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def _get_thread_lock(thread_id: str) -> asyncio.Lock:
    """Obtiene (o crea) un lock por thread para serializar runs."""
    if thread_id not in THREAD_LOCKS:
        THREAD_LOCKS[thread_id] = asyncio.Lock()
    return THREAD_LOCKS[thread_id]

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
        run = await client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant_id
        )
        
        # Esperar a que se complete
        completed_run = await wait_for_run_completion(thread_id, run.id)
        
        # Obtener mensajes
        messages = await client.beta.threads.messages.list(thread_id=thread_id)
        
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
    import sys
    start_time = time.time()
    while time.time() - start_time < max_wait:
        run = await client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run_id)
        status = run.status
        if status == "completed":
            return run
        elif status == "requires_action":
            return run
        elif status in ["failed", "cancelled", "expired"]:
            error_msg = f"Run ended with status: {status}"
            if hasattr(run, 'last_error') and run.last_error:
                error_msg += f" - Error: {run.last_error}"
            print(f"[WAIT_RUN] {error_msg}", file=sys.stderr)
            sys.stderr.flush()
            raise Exception(error_msg)
        await asyncio.sleep(1)
    raise Exception("Timeout waiting for run completion")


async def cancel_active_runs(thread_id: str) -> None:
    """
    Cancela cualquier run activo en el thread para evitar error 400.
    
    Args:
        thread_id: ID del thread
    """
    import sys
    try:
        # Listar runs activos
        runs = await client.beta.threads.runs.list(thread_id=thread_id, limit=10)
        
        for run in runs.data:
            if run.status in ["queued", "in_progress", "requires_action"]:
                print(f"[CANCEL_RUN] Cancelando run activo: {run.id} (status: {run.status})", file=sys.stderr)
                sys.stderr.flush()
                try:
                    await client.beta.threads.runs.cancel(thread_id=thread_id, run_id=run.id)
                    print(f"[CANCEL_RUN] Run {run.id} cancelado exitosamente", file=sys.stderr)
                    sys.stderr.flush()
                except Exception as e:
                    print(f"[CANCEL_RUN] Error cancelando run {run.id}: {e}", file=sys.stderr)
                    sys.stderr.flush()
    except Exception as e:
        print(f"[CANCEL_RUN] Error listando/cancelando runs: {e}", file=sys.stderr)
        sys.stderr.flush()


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
    import sys
    try:
        # Serializar operaciones por thread para evitar "run active" 400
        lock = _get_thread_lock(thread_id)
        async with lock:
            # Log de inicio
            print(f"[PROCESS_MESSAGE] Iniciando para {agent_name}, thread={thread_id}, assistant={assistant_id}", file=sys.stderr)
            sys.stderr.flush()
            
            # CRÍTICO: Cancelar cualquier run activo antes de proceder
            await cancel_active_runs(thread_id)
            
            # Agregar mensaje al thread
            await client.beta.threads.messages.create(
                thread_id=thread_id,
                role="user",
                content=message
            )
            print(f"[PROCESS_MESSAGE] Mensaje agregado al thread", file=sys.stderr)
            sys.stderr.flush()
            
            # Crear run
            run = await client.beta.threads.runs.create(
                thread_id=thread_id,
                assistant_id=assistant_id
            )
            print(f"[PROCESS_MESSAGE] Run creado: {run.id}", file=sys.stderr)
            sys.stderr.flush()
            
            # Esperar a que se complete
            completed_run = await wait_for_run_completion(thread_id, run.id)
            print(f"[PROCESS_MESSAGE] Run completado: {completed_run.status}", file=sys.stderr)
            sys.stderr.flush()
            
            # Obtener mensajes
            messages = await client.beta.threads.messages.list(thread_id=thread_id)
            print(f"[PROCESS_MESSAGE] Obtenidos {len(messages.data)} mensajes", file=sys.stderr)
            sys.stderr.flush()
            
            # Obtener última respuesta del assistant
            for msg in messages.data:
                if msg.role == "assistant":
                    if msg.content and len(msg.content) > 0:
                        # msg.content[0].text es un objeto Text, extraer el valor string
                        text_obj = msg.content[0].text
                        response = text_obj.value if hasattr(text_obj, 'value') else str(text_obj)
                        print(f"[PROCESS_MESSAGE] Respuesta obtenida: {response[:100]}", file=sys.stderr)
                        sys.stderr.flush()
                        return response
            
            print(f"[PROCESS_MESSAGE] No se encontró respuesta del assistant", file=sys.stderr)
            sys.stderr.flush()
            return "No response from assistant"
        
    except Exception as e:
        print(f"[ERROR PROCESS_MESSAGE] {str(e)}", file=sys.stderr)
        import traceback
        print(f"[ERROR PROCESS_MESSAGE] Traceback: {traceback.format_exc()}", file=sys.stderr)
        sys.stderr.flush()
        raise Exception(f"Error processing message: {str(e)}")


async def get_all_conversation_messages(thread_id: str) -> list:
    """
    Obtiene todos los mensajes de una conversación (con paginación).
    
    Args:
        thread_id: ID del thread
        
    Returns:
        Lista de mensajes formateados
    """
    try:
        conversation = []
        
        # Usar paginación para obtener todos los mensajes
        messages_list = await client.beta.threads.messages.list(thread_id=thread_id, limit=100)
        
        # Procesar primer batch
        for msg in reversed(messages_list.data):
            role = msg.role
            if msg.content and len(msg.content) > 0:
                text_obj = msg.content[0].text
                content = text_obj.value if hasattr(text_obj, 'value') else str(text_obj)
                conversation.append({
                    'role': role,
                    'content': content,
                    'timestamp': msg.created_at
                })
        
        # Continuar con batches siguientes si existen
        while hasattr(messages_list, 'has_more') and messages_list.has_more:
            # Obtener siguiente página
            messages_list = await client.beta.threads.messages.list(
                thread_id=thread_id,
                limit=100,
                after=messages_list.data[-1].id
            )
            
            # Procesar batch
            for msg in reversed(messages_list.data):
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


async def extract_brand_evaluation(conversation: list) -> str:
    """
    Extrae solo la evaluación/diagnóstico de marca personal del agente.
    Busca los mensajes del asistente que contengan el análisis de marca.
    
    Args:
        conversation: Lista de mensajes de la conversación
        
    Returns:
        Texto de la evaluación de marca personal
    """
    try:
        # Obtener solo mensajes del asistente (son las respuestas del agente)
        assistant_messages = [
            msg['content'] for msg in conversation 
            if msg['role'] == 'assistant'
        ]
        
        # Buscar el mensaje más largo del asistente (usualmente es la evaluación)
        # O buscar mensajes que contengan palabras clave de evaluación
        evaluation_keywords = [
            'evaluación', 'diagnóstico', 'análisis', 'marca personal',
            'fortalezas', 'oportunidades', 'recomendaciones',
            'brand', 'assessment', 'evaluation'
        ]
        
        # Primero, buscar mensaje que contenga palabras clave
        for msg in assistant_messages:
            msg_lower = msg.lower()
            if any(keyword in msg_lower for keyword in evaluation_keywords):
                # Si el mensaje tiene más de 200 caracteres, probablemente es la evaluación
                if len(msg) > 200:
                    return msg
        
        # Si no encontramos con keywords, usar el mensaje más largo del asistente
        if assistant_messages:
            longest_msg = max(assistant_messages, key=len)
            if len(longest_msg) > 200:  # Solo si es suficientemente largo
                return longest_msg
        
        # Fallback: retornar todos los mensajes del asistente
        return "\n\n---\n\n".join(assistant_messages) if assistant_messages else "No se encontró evaluación"
        
    except Exception as e:
        return f"Error extrayendo evaluación: {str(e)}"


async def send_to_make_webhook(
    user_data: Dict[str, str],
    conversation: list,
    agent_name: str,
    thread_id: str
) -> Dict[str, Any]:
    """
    Envía datos del usuario y SOLO la evaluación de marca personal a Make.com webhook.
    Make se encargará de:
    - Crear/actualizar contacto en GoHighLevel
    - Enviar email a hola@esssentia.com con la evaluación
    - Cualquier otra integración
    
    Args:
        user_data: Datos del usuario (nombre, email, telefono)
        conversation: Lista de mensajes de la conversación
        agent_name: Nombre del agente
        thread_id: ID del thread
        
    Returns:
        Respuesta de Make.com
    """
    try:
        make_webhook_url = os.getenv("MAKE_WEBHOOK_URL")
        
        if not make_webhook_url:
            return {"status": "warning", "message": "Make.com webhook not configured"}
        
        # Extraer SOLO la evaluación de marca personal
        brand_evaluation = await extract_brand_evaluation(conversation)
        
        # Enviar payload con solo la evaluación (no toda la conversación)
        payload = {
            "user_name": user_data.get('nombre', ''),
            "user_email": user_data.get('email', ''),
            "user_phone": user_data.get('telefono', ''),
            "agent_name": agent_name,
            "thread_id": thread_id,
            "brand_evaluation": brand_evaluation,  # Solo la evaluación
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(make_webhook_url, json=payload, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status in [200, 201, 202]:
                    try:
                        result = await resp.json()
                        return {"status": "success", "data": result}
                    except:
                        return {"status": "success", "message": f"HTTP {resp.status}"}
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
        response = await client.chat.completions.create(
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