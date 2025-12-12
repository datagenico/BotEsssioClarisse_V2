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
# import chainlit as cl  # No necesario para FastAPI

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Global configuration
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")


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


async def handle_tool_call(tool_call) -> Dict[str, Any]:
    """
    Maneja las llamadas a herramientas del assistant.
    Actualmente soporta: enviar_lead_make
    
    Args:
        tool_call: El tool call a procesar
        
    Returns:
        Dict con tool_call_id y output
    """
    function_name = tool_call.function.name
    
    if function_name == "enviar_lead_make":
        try:
            arguments = json.loads(tool_call.function.arguments)
            payload = {
                "nombre": arguments.get("nombre", ""),
                "apellido": arguments.get("apellido", ""),
                "email": arguments.get("email", ""),
                "resultado_analisis": arguments.get("resultado_analisis", "")
            }
            
            if MAKE_WEBHOOK_URL:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        MAKE_WEBHOOK_URL,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=10
                    ) as response:
                        if response.status == 200:
                            return {
                                "tool_call_id": tool_call.id,
                                "output": json.dumps({"success": True, "message": "Lead sent"})
                            }
                        else:
                            return {
                                "tool_call_id": tool_call.id,
                                "output": json.dumps({"success": False, "message": f"Error: {response.status}"})
                            }
            
            return {
                "tool_call_id": tool_call.id,
                "output": json.dumps({"success": False, "message": "No Webhook URL"})
            }
        except Exception as e:
            return {
                "tool_call_id": tool_call.id,
                "output": json.dumps({"success": False, "message": str(e)})
            }
    
    return {
        "tool_call_id": tool_call.id,
        "output": json.dumps({"success": False, "message": "Function not found"})
    }


async def process_message_chainlit(thread_id: str, user_message: str, assistant_id: str) -> Optional[str]:
    """
    Procesa un mensaje del usuario usando el assistant especificado.
    
    Args:
        thread_id: ID del thread
        user_message: Mensaje del usuario
        assistant_id: ID del assistant a usar
        
    Returns:
        Respuesta del assistant o None si no hay respuesta
    """
    try:
        # Crear mensaje del usuario
        client.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=user_message
        )
        
        # Crear y ejecutar el run
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant_id
        )
        run = await wait_for_run_completion(thread_id, run.id)
        
        # Manejar tool calls si es necesario
        while run.status == "requires_action":
            tool_outputs = []
            if run.required_action and run.required_action.submit_tool_outputs:
                tool_calls = run.required_action.submit_tool_outputs.tool_calls
                for tool_call in tool_calls:
                    output = await handle_tool_call(tool_call)
                    tool_outputs.append(output)
                
                # Resubmit tool outputs
                run = client.beta.threads.runs.submit_tool_outputs(
                    thread_id=thread_id,
                    run_id=run.id,
                    tool_outputs=tool_outputs
                )
                run = await wait_for_run_completion(thread_id, run.id)
        
        # Obtener la respuesta del assistant
        if run.status == "completed":
            messages = client.beta.threads.messages.list(
                thread_id=thread_id,
                order="desc",
                limit=1
            )
            if messages.data and messages.data[0].role == "assistant":
                text_content = ""
                for content in messages.data[0].content:
                    if content.type == "text":
                        text_content += content.text.value
                return text_content
        
        return None
    except Exception as e:
        raise Exception(f"Processing error: {e}")
