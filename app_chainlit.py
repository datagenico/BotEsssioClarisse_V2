#!/usr/bin/env python3
"""
Esssentiardo AI - Chainlit Application
OpenAI Assistant chat interface with function calling support.
"""

import os
import time
import json
import asyncio
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
import aiohttp
import shutil
import chainlit as cl


# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
ASSISTANT_ID = os.getenv("ASSISTANT_ID")
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")


async def handle_tool_call(tool_call) -> Dict[str, Any]:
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
        try:
            arguments = json.loads(tool_call.function.arguments)
            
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
            
            # Send to Make webhook asynchronously
            if MAKE_WEBHOOK_URL:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        MAKE_WEBHOOK_URL,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=10
                    ) as response:
                        response_text = await response.text()
                        
                        if response.status == 200:
                            return {
                                "tool_call_id": tool_call.id,
                                "output": json.dumps({
                                    "success": True,
                                    "message": "Lead enviado correctamente a Make",
                                    "status_code": response.status
                                })
                            }
                        else:
                            return {
                                "tool_call_id": tool_call.id,
                                "output": json.dumps({
                                    "success": False,
                                    "message": f"Error al enviar lead: {response.status}",
                                    "error": response_text
                                })
                            }
            else:
                 return {
                    "tool_call_id": tool_call.id,
                    "output": json.dumps({
                        "success": False,
                        "message": "Error: MAKE_WEBHOOK_URL no configurado"
                    })
                }
                
        except Exception as e:
            return {
                "tool_call_id": tool_call.id,
                "output": json.dumps({
                    "success": False,
                    "message": f"Error: {str(e)}"
                })
            }
    else:
        return {
            "tool_call_id": tool_call.id,
            "output": json.dumps({
                "success": False,
                "message": f"Función {function_name} no implementada"
            })
        }


async def wait_for_run_completion(thread_id: str, run_id: str, max_wait: int = 60) -> Any:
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
        # Note: OpenAI SDK 'retrieve' is synchronous by default unless using AsyncOpenAI
        # We wrap it in a thread executor if strictly needed, but for low frequency polling it's okay-ish.
        # Ideally we should migrate to AsyncOpenAI completely, but this fits the current scope.
        # To avoid blocking loop significantly, we rely on the sleep below.
        run = client.beta.threads.runs.retrieve(
            thread_id=thread_id,
            run_id=run_id
        )
        
        status = run.status
        
        if status == "completed":
            return run
        elif status == "requires_action":
            return run
        elif status in ["failed", "cancelled", "expired"]:
            raise Exception(f"Run terminó con estado: {status}")
        
        # Wait before next poll
        await cl.sleep(1)
    
    raise Exception("Timeout esperando completar el run")


async def process_message_chainlit(thread_id: str, user_message: str) -> Optional[str]:
    """
    Process a user message with the assistant for Chainlit.
    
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
        
        # Retrieve the correct Assistant ID for this session
        current_assistant_id = cl.user_session.get("current_assistant_id")
        if not current_assistant_id:
             current_assistant_id = ASSISTANT_ID # Fallback
             
        # Create and run
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=current_assistant_id
        )
        
        # Wait for completion or action required
        run = await wait_for_run_completion(thread_id, run.id)
        
        # Handle requires_action (function calling)
        while run.status == "requires_action":
            tool_outputs = []
            
            if run.required_action and run.required_action.submit_tool_outputs:
                tool_calls = run.required_action.submit_tool_outputs.tool_calls
                
                # Show feedback that we're calling a function
                async with cl.Step(name="🔧 Ejecutando función", type="tool") as step:
                    for tool_call in tool_calls:
                        function_name = tool_call.function.name
                        arguments = json.loads(tool_call.function.arguments)
                        
                        step.output = f"Llamando a `{function_name}` con:\n```json\n{json.dumps(arguments, indent=2, ensure_ascii=False)}\n```"
                        
                        # Await the async tool handler
                        output = await handle_tool_call(tool_call)
                        tool_outputs.append(output)
                
                # Submit tool outputs back to OpenAI
                run = client.beta.threads.runs.submit_tool_outputs(
                    thread_id=thread_id,
                    run_id=run.id,
                    tool_outputs=tool_outputs
                )
                
                # Wait again for completion
                run = await wait_for_run_completion(thread_id, run.id)
        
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
        raise Exception(f"Error procesando mensaje: {e}")




@cl.set_chat_profiles
async def chat_profile():
    """Define chat profiles for different interaction modes."""
    return [
        cl.ChatProfile(
            name="esssio",
            icon="/public/icon-chile.svg",
            markdown_description="""# Háblame al Chile
### Esssio

**Respuestas ultrarrápidas y precisas.**
Sin rodeos, directo al punto. Máxima eficiencia para quienes no tienen tiempo que perder.""",
        ),
        cl.ChatProfile(
            name="clarissse",
            icon="/public/icon-bonito.svg",
            markdown_description="""# Háblame Bonito
### Clarissse

**Experiencia cálida y personalizada.**
Respuestas detalladas con empatía y comprensión. Ideal para explorar ideas con profundidad y calma.""",
        ),
    ]


@cl.on_chat_start
async def start():
    """Initialize chat session when user connects."""
    
    # Prevent double execution
    if cl.user_session.get("welcome_sent"):
        return
    cl.user_session.set("welcome_sent", True)

    # Validate environment variables (Strict)
    if not os.getenv("OPENAI_API_KEY"):
         await cl.Message(
            content="🚨 **Error Crítico**: OPENAI_API_KEY no está configurada."
        ).send()
         return

    # Select specific Assistant ID based on model choice
    selected_assistant_id = None
    
    if chat_profile == "esssio":
        selected_assistant_id = os.getenv("ASSISTANT_ID_ESSSIO")
    elif chat_profile == "clarissse":
        selected_assistant_id = os.getenv("ASSISTANT_ID_CLARISSSE")
        
    # Fallback to default if specific ID is missing
    if not selected_assistant_id:
        print(f"DEBUG: No specific ID for {chat_profile}, using default.")
        selected_assistant_id = os.getenv("ASSISTANT_ID")

    if not selected_assistant_id:
        await cl.Message(
            content="🚨 **Error Crítico**: No se encontró un ID de Asistente válido para este modelo."
        ).send()
        return
        
    # Store the selected ID for this session
    cl.user_session.set("current_assistant_id", selected_assistant_id)
    print(f"DEBUG: Using Assistant ID: {selected_assistant_id} for profile {chat_profile}")
    
    if not MAKE_WEBHOOK_URL:
        await cl.Message(
            content="⚠️ **Advertencia**: MAKE_WEBHOOK_URL no está configurado. La función `enviar_lead_make` no funcionará."
        ).send()
    
    
    # Logic fix: Priority to query params to allow deep linking / redirection override
    # Logic fix: Priority to custom 'profile' parameter to FORCE override
    
    params = cl.user_session.get("query_params")
    
    # Debug info
    print(f"DEBUG: RAW params from session: {params}")
    
    # 1. Custom param 'profile' (Highest priority)
    if params and params.get("profile"):
         print(f"DEBUG: Found custom 'profile' param: {params.get('profile')}")
         chat_profile = params.get("profile")
         cl.user_session.set("chat_profile", chat_profile)
    
    # 2. Standard param 'chat_profile' (Medium priority)
    elif params and params.get("chat_profile"):
         print(f"DEBUG: Found standard 'chat_profile' param: {params.get('chat_profile')}")
         chat_profile = params.get("chat_profile")
         cl.user_session.set("chat_profile", chat_profile)
         
    # 3. Session / Default (Lowest priority)
    else:
         chat_profile = cl.user_session.get("chat_profile")
         print(f"DEBUG: Using fallback session chat_profile: {chat_profile}")

    # Debug: log the final decision
    print(f"DEBUG: FINAL Decision -> chat_profile: {chat_profile}")
    
    # Create a new OpenAI thread
    try:
        thread = client.beta.threads.create()
        thread_id = thread.id
        
        # Store thread_id in user session
        cl.user_session.set("thread_id", thread_id)
        
        # Customize welcome message based on profile
        if chat_profile == "esssio":
            author_name = "Esssio"
            welcome_msg = """¡Quiúbole, compa! 😄🔥
Bienvenido a la Forja. Aquí no venimos a saludar nomás… venimos a templar tu marca.

Pero antes de aventarnos al fuego sagrado:

¿Cómo te llamas, maestro?
(Para hablarte como se merece un futuro referente.)
"""
        elif chat_profile == "clarissse":
            author_name = "Clarissse"
            welcome_msg = """¡Hola! Es un placer tenerte aquí. Estoy aquí para ayudarte de la manera más cálida y personalizada posible. ¿En qué puedo asistirte hoy?
"""
        else:
            author_name = "Assistant"
            # Fallback message showing what profile was detected
            welcome_msg = f"""¡Bienvenido! Tu sesión ha sido iniciada.

Perfil detectado: {chat_profile if chat_profile else 'ninguno (usando default)'}

¿En qué puedo ayudarte hoy?
"""
        
        # Send welcome message with streaming effect
        msg = cl.Message(content="", author=author_name)
        await msg.send()
        
        # Stream the message character by character for typewriter effect
        for char in welcome_msg:
            await msg.stream_token(char)
            await asyncio.sleep(0.01)  # Delay between characters
        
        await msg.update()
        
    except Exception as e:
        await cl.Message(
            content=f"Error creando thread: {e}"
        ).send()



@cl.on_message
async def main(message: cl.Message):
    """Handle incoming messages from the user."""
    
    # Get thread_id from session
    thread_id = cl.user_session.get("thread_id")
    
    if not thread_id:
        await cl.Message(
            content="❌ Error: No hay una sesión activa. Por favor, recarga la página."
        ).send()
        return
    
    # Create a message to show we're processing
    msg = cl.Message(content="")
    await msg.send()
    
    try:
        # Process the message with OpenAI Assistant
        response = await process_message_chainlit(thread_id, message.content)
        
        if response:
            # Update the message with the response
            msg.content = response
            await msg.update()
        else:
            msg.content = "⚠️ No se pudo obtener respuesta del asistente. Por favor, intenta de nuevo."
            await msg.update()
            
    except Exception as e:
        msg.content = f"❌ Error: {str(e)}"
        await msg.update()


if __name__ == "__main__":
    # This is just for reference, Chainlit apps are run with: chainlit run app_chainlit.py
    pass
