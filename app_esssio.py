import os
import time
import json
import asyncio
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
import aiohttp
import chainlit as cl

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# HARDCODED CONFIGURATION FOR ESSSIO
ASSISTANT_ID = os.getenv("ASSISTANT_ID_ESSSIO")
# Fallback if missing
if not ASSISTANT_ID:
    ASSISTANT_ID = os.getenv("ASSISTANT_ID")

MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")

async def wait_for_run_completion(thread_id: str, run_id: str, max_wait: int = 60) -> Any:
    # ... (Same logic as original) ...
    start_time = time.time()
    while time.time() - start_time < max_wait:
        run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run_id)
        status = run.status
        if status == "completed": return run
        elif status == "requires_action": return run
        elif status in ["failed", "cancelled", "expired"]: raise Exception(f"Run ended with status: {status}")
        await cl.sleep(1)
    raise Exception("Timeout waiting for run completion")

async def handle_tool_call(tool_call) -> Dict[str, Any]:
    # ... (Same tool logic) ...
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
                    async with session.post(MAKE_WEBHOOK_URL, json=payload, headers={"Content-Type": "application/json"}, timeout=10) as response:
                        if response.status == 200:
                            return {"tool_call_id": tool_call.id, "output": json.dumps({"success": True, "message": "Lead sent"})}
                        else:
                            return {"tool_call_id": tool_call.id, "output": json.dumps({"success": False, "message": f"Error: {response.status}"})}
            return {"tool_call_id": tool_call.id, "output": json.dumps({"success": False, "message": "No Webhook URL"})}
        except Exception as e:
            return {"tool_call_id": tool_call.id, "output": json.dumps({"success": False, "message": str(e)})}
    return {"tool_call_id": tool_call.id, "output": json.dumps({"success": False, "message": "Function not found"})}

async def process_message_chainlit(thread_id: str, user_message: str) -> Optional[str]:
    # ... (Same logic) ...
    try:
        client.beta.threads.messages.create(thread_id=thread_id, role="user", content=user_message)
        run = client.beta.threads.runs.create(thread_id=thread_id, assistant_id=ASSISTANT_ID)
        run = await wait_for_run_completion(thread_id, run.id)
        
        while run.status == "requires_action":
            tool_outputs = []
            if run.required_action and run.required_action.submit_tool_outputs:
                tool_calls = run.required_action.submit_tool_outputs.tool_calls
                async with cl.Step(name="🔧 Ejecutando función", type="tool") as step:
                    for tool_call in tool_calls:
                        step.output = f"Calling tool..."
                        output = await handle_tool_call(tool_call)
                        tool_outputs.append(output)
                run = client.beta.threads.runs.submit_tool_outputs(thread_id=thread_id, run_id=run.id, tool_outputs=tool_outputs)
                run = await wait_for_run_completion(thread_id, run.id)
        
        if run.status == "completed":
            messages = client.beta.threads.messages.list(thread_id=thread_id, order="desc", limit=1)
            if messages.data and messages.data[0].role == "assistant":
                text_content = ""
                for content in messages.data[0].content:
                    if content.type == "text": text_content += content.text.value
                return text_content
        return None
    except Exception as e:
        raise Exception(f"Processing error: {e}")

@cl.on_chat_start
async def start():
    # ESSSIO SPECIFIC STARTUP
    if not ASSISTANT_ID:
        await cl.Message(content="🚨 Error: ASSISTANT_ID_ESSSIO not configured.").send()
        return

    try:
        thread = client.beta.threads.create()
        cl.user_session.set("thread_id", thread.id)
        
        # Hardcoded Esssio Welcome
        welcome_msg = """¡Quiúbole, compa! 😄🔥
Bienvenido a la Forja. Aquí no venimos a saludar nomás… venimos a templar tu marca.

Pero antes de aventarnos al fuego sagrado:

¿Cómo te llamas, maestro?
(Para hablarte como se merece un futuro referente.)"""
        
        msg = cl.Message(content="", author="Esssio")
        await msg.send()
        
        for char in welcome_msg:
            await msg.stream_token(char)
            await asyncio.sleep(0.01)
        await msg.update()
        
    except Exception as e:
        await cl.Message(content=f"Error starting chat: {e}").send()

@cl.on_message
async def main(message: cl.Message):
    thread_id = cl.user_session.get("thread_id")
    if not thread_id:
        await cl.Message(content="Session expired. Reload.").send()
        return
    
    msg = cl.Message(content="")
    await msg.send()
    
    try:
        response = await process_message_chainlit(thread_id, message.content)
        if response:
            msg.content = response
            await msg.update()
        else:
            msg.content = "⚠️ No response."
            await msg.update()
    except Exception as e:
        msg.content = f"Error: {str(e)}"
        await msg.update()
