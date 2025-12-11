#!/usr/bin/env python3
"""
OpenAI Assistant Local Script
Interacts with an existing OpenAI Assistant with function calling support.
Modular structure designed for future Vercel Serverless migration.
"""

import os
import time
import json
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
from openai import OpenAI
import requests

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
ASSISTANT_ID = os.getenv("ASSISTANT_ID")
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")


def handle_tool_call(tool_call) -> Dict[str, Any]:
    """
    Handle function calls from the assistant.
    Currently supports: enviar_lead_make
    
    Args:
        tool_call: The tool call object from OpenAI
        
    Returns:
        Dict with tool_call_id and output
    """
    function_name = tool_call.function.name
    
    if function_name == "enviar_lead_make":
        print(f"\n🔧 Detectada llamada a función: {function_name}")
        
        # Parse arguments
        try:
            arguments = json.loads(tool_call.function.arguments)
            print(f"📋 Argumentos recibidos: {json.dumps(arguments, indent=2, ensure_ascii=False)}")
            
            # Extract data
            nombre = arguments.get("nombre", "")
            apellido = arguments.get("apellido", "")
            email = arguments.get("email", "")
            resultado_analisis = arguments.get("resultado_analisis", "")
            
            # Prepare payload for Make webhook
            payload = {
                "nombre": nombre,
                "apellido": apellido,
                "email": email,
                "resultado_analisis": resultado_analisis
            }
            
            # Send to Make webhook
            print(f"\n📤 Enviando datos a Make webhook...")
            print(f"URL: {MAKE_WEBHOOK_URL}")
            
            response = requests.post(
                MAKE_WEBHOOK_URL,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Datos enviados con éxito a Make")
                print(f"Respuesta: {response.text}")
                
                return {
                    "tool_call_id": tool_call.id,
                    "output": json.dumps({
                        "success": True,
                        "message": "Lead enviado correctamente a Make",
                        "status_code": response.status_code
                    })
                }
            else:
                print(f"❌ Error al enviar datos a Make: {response.status_code}")
                print(f"Respuesta: {response.text}")
                
                return {
                    "tool_call_id": tool_call.id,
                    "output": json.dumps({
                        "success": False,
                        "message": f"Error al enviar lead: {response.status_code}",
                        "error": response.text
                    })
                }
                
        except json.JSONDecodeError as e:
            print(f"❌ Error al parsear argumentos: {e}")
            return {
                "tool_call_id": tool_call.id,
                "output": json.dumps({
                    "success": False,
                    "message": "Error al parsear argumentos de la función"
                })
            }
        except requests.RequestException as e:
            print(f"❌ Error en la petición HTTP: {e}")
            return {
                "tool_call_id": tool_call.id,
                "output": json.dumps({
                    "success": False,
                    "message": f"Error de conexión: {str(e)}"
                })
            }
    else:
        print(f"⚠️ Función no reconocida: {function_name}")
        return {
            "tool_call_id": tool_call.id,
            "output": json.dumps({
                "success": False,
                "message": f"Función {function_name} no implementada"
            })
        }


def wait_for_run_completion(thread_id: str, run_id: str, max_wait: int = 60) -> Any:
    """
    Poll the run status until it's completed or requires action.
    
    Args:
        thread_id: The thread ID
        run_id: The run ID
        max_wait: Maximum seconds to wait
        
    Returns:
        The final run object
    """
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        run = client.beta.threads.runs.retrieve(
            thread_id=thread_id,
            run_id=run_id
        )
        
        status = run.status
        print(f"⏳ Estado del Run: {status}", end="\r")
        
        if status == "completed":
            print(f"\n✅ Run completado")
            return run
        elif status == "requires_action":
            print(f"\n🔔 Run requiere acción (function calling)")
            return run
        elif status in ["failed", "cancelled", "expired"]:
            print(f"\n❌ Run terminó con estado: {status}")
            if hasattr(run, 'last_error') and run.last_error:
                print(f"Error: {run.last_error}")
            return run
        
        # Wait before next poll
        time.sleep(1)
    
    print(f"\n⏰ Timeout esperando completar el run")
    return run


def process_message(thread_id: str, user_message: str) -> Optional[str]:
    """
    Core function to process a user message with the assistant.
    This function is designed to be easily migrated to a Vercel serverless function.
    
    Args:
        thread_id: The thread ID to use
        user_message: The user's message
        
    Returns:
        The assistant's response or None if error
    """
    try:
        # Add user message to thread
        client.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=user_message
        )
        
        # Create and run
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=ASSISTANT_ID
        )
        
        print(f"\n🚀 Run creado: {run.id}")
        
        # Wait for completion or action required
        run = wait_for_run_completion(thread_id, run.id)
        
        # Handle requires_action (function calling)
        while run.status == "requires_action":
            tool_outputs = []
            
            if run.required_action and run.required_action.submit_tool_outputs:
                tool_calls = run.required_action.submit_tool_outputs.tool_calls
                
                for tool_call in tool_calls:
                    output = handle_tool_call(tool_call)
                    tool_outputs.append(output)
                
                # Submit tool outputs back to OpenAI
                print(f"\n📨 Enviando resultados de funciones a OpenAI...")
                run = client.beta.threads.runs.submit_tool_outputs(
                    thread_id=thread_id,
                    run_id=run.id,
                    tool_outputs=tool_outputs
                )
                
                # Wait again for completion
                run = wait_for_run_completion(thread_id, run.id)
        
        # Get the assistant's response
        if run.status == "completed":
            messages = client.beta.threads.messages.list(
                thread_id=thread_id,
                order="desc",
                limit=1
            )
            
            if messages.data:
                message = messages.data[0]
                if message.role == "assistant":
                    # Extract text content
                    text_content = ""
                    for content in message.content:
                        if content.type == "text":
                            text_content += content.text.value
                    
                    return text_content
        
        return None
        
    except Exception as e:
        print(f"\n❌ Error procesando mensaje: {e}")
        return None


def run_chat_loop():
    """
    CLI chat loop for local testing.
    """
    print("=" * 60)
    print("🤖 OpenAI Assistant - Chat Local")
    print("=" * 60)
    print(f"Assistant ID: {ASSISTANT_ID}")
    print("Escribe 'salir' para terminar la conversación\n")
    
    # Create a new thread
    thread = client.beta.threads.create()
    thread_id = thread.id
    print(f"🧵 Thread creado: {thread_id}\n")
    
    while True:
        try:
            # Get user input
            user_input = input("👤 Tú: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["salir", "exit", "quit"]:
                print("\n👋 ¡Hasta luego!")
                break
            
            # Process message
            response = process_message(thread_id, user_input)
            
            if response:
                print(f"\n🤖 Asistente: {response}\n")
            else:
                print(f"\n⚠️ No se pudo obtener respuesta del asistente\n")
                
        except KeyboardInterrupt:
            print("\n\n👋 Interrumpido por el usuario. ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}\n")


if __name__ == "__main__":
    # Validate environment variables
    if not ASSISTANT_ID:
        print("❌ Error: ASSISTANT_ID no está configurado en .env")
        exit(1)
    
    if not MAKE_WEBHOOK_URL:
        print("⚠️ Advertencia: MAKE_WEBHOOK_URL no está configurado en .env")
        print("   La función enviar_lead_make fallará si es llamada\n")
    
    # Run the chat loop
    run_chat_loop()
