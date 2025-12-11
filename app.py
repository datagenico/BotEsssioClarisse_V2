#!/usr/bin/env python3
"""
Esssentiardo AI - Ultra Premium Chat Interface
World-Class Design with Custom HTML/CSS/JavaScript
"""

import os
import time
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
import requests
import streamlit as st
import streamlit.components.v1 as components

# Load environment variables
load_dotenv()

# Initialize OpenAI client
@st.cache_resource
def get_openai_client():
    """Initialize and cache the OpenAI client."""
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

client = get_openai_client()
ASSISTANT_ID = os.getenv("ASSISTANT_ID")
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")


def handle_tool_call(tool_call) -> Dict[str, Any]:
    """Handle function calls from the assistant."""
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
            
            response = requests.post(
                MAKE_WEBHOOK_URL,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "tool_call_id": tool_call.id,
                    "output": json.dumps({
                        "success": True,
                        "message": "Lead enviado correctamente a Make",
                        "status_code": response.status_code
                    })
                }
            else:
                return {
                    "tool_call_id": tool_call.id,
                    "output": json.dumps({
                        "success": False,
                        "message": f"Error al enviar lead: {response.status_code}",
                        "error": response.text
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


def wait_for_run_completion(thread_id: str, run_id: str, status_container, max_wait: int = 60) -> Any:
    """Poll the run status until it's completed or requires action."""
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run_id)
        status = run.status
        
        if status in ["queued", "in_progress"]:
            with status_container:
                st.markdown("""
                    <div class="typing-container">
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                        <div class="typing-dot"></div>
                    </div>
                """, unsafe_allow_html=True)
                time.sleep(0.5)
        elif status == "completed":
            return run
        elif status == "requires_action":
            return run
        elif status in ["failed", "cancelled", "expired"]:
            status_container.error(f"Error: {status}")
            return run
        
        time.sleep(1)
    
    status_container.warning("Timeout esperando respuesta")
    return run


def process_message_with_ui(thread_id: str, user_message: str) -> Optional[str]:
    """Process a user message with the assistant and update UI."""
    try:
        client.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=user_message
        )
        
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=ASSISTANT_ID
        )
        
        status_container = st.empty()
        run = wait_for_run_completion(thread_id, run.id, status_container)
        
        while run.status == "requires_action":
            tool_outputs = []
            
            if run.required_action and run.required_action.submit_tool_outputs:
                tool_calls = run.required_action.submit_tool_outputs.tool_calls
                
                for tool_call in tool_calls:
                    output = handle_tool_call(tool_call)
                    tool_outputs.append(output)
                
                run = client.beta.threads.runs.submit_tool_outputs(
                    thread_id=thread_id,
                    run_id=run.id,
                    tool_outputs=tool_outputs
                )
                
                run = wait_for_run_completion(thread_id, run.id, status_container)
        
        status_container.empty()
        
        if run.status == "completed":
            messages = client.beta.threads.messages.list(
                thread_id=thread_id,
                order="desc",
                limit=1
            )
            
            if messages.data:
                message = messages.data[0]
                if message.role == "assistant":
                    text_content = ""
                    for content in message.content:
                        if content.type == "text":
                            text_content += content.text.value
                    return text_content
        
        return None
        
    except Exception as e:
        st.error(f"✕ Error procesando mensaje: {e}")
        return None


def initialize_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "thread_id" not in st.session_state:
        try:
            thread = client.beta.threads.create()
            st.session_state.thread_id = thread.id
        except Exception as e:
            st.error(f"✕ Error creando thread: {e}")
            st.session_state.thread_id = None


def inject_custom_ui():
    """Inject ultra-premium custom HTML/CSS/JavaScript"""
    components.html("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap');
    
    :root {
        --primary: #6366f1;
        --primary-light: #818cf8;
        --primary-dark: #4f46e5;
        --secondary: #ec4899;
        --accent: #8b5cf6;
        --bg-dark: #0a0a0f;
        --bg-darker: #050508;
        --text-primary: #ffffff;
        --text-secondary: #a1a1aa;
        --glow: rgba(99, 102, 241, 0.5);
    }
    
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    body {
        font-family: 'Inter', sans-serif;
        overflow-x: hidden;
    }
    
    /* Animated Mesh Gradient Background */
    #mesh-gradient {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        z-index: -1;
        background: linear-gradient(135deg, #0a0a0f 0%, #1a0f2e 100%);
    }
    
    .gradient-blob {
        position: absolute;
        border-radius: 50%;
        filter: blur(80px);
        opacity: 0.4;
        animation: float 20s infinite ease-in-out;
    }
    
    .blob-1 {
        width: 500px;
        height: 500px;
        background: radial-gradient(circle, var(--primary) 0%, transparent 70%);
        top: -10%;
        left: -10%;
        animation-delay: 0s;
    }
    
    .blob-2 {
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, var(--secondary) 0%, transparent 70%);
        top: 50%;
        right: -10%;
        animation-delay: -7s;
    }
    
    .blob-3 {
        width: 450px;
        height: 450px;
        background: radial-gradient(circle, var(--accent) 0%, transparent 70%);
        bottom: -10%;
        left: 30%;
        animation-delay: -14s;
    }
    
    @keyframes float {
        0%, 100% {
            transform: translate(0, 0) scale(1);
        }
        33% {
            transform: translate(100px, -100px) scale(1.1);
        }
        66% {
            transform: translate(-50px, 50px) scale(0.9);
        }
    }
    
    /* Particle System */
    #particles {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: 0;
        pointer-events: none;
    }
    
    .particle {
        position: absolute;
        width: 2px;
        height: 2px;
        background: rgba(255, 255, 255, 0.5);
        border-radius: 50%;
        animation: particle-float 15s infinite linear;
    }
    
    @keyframes particle-float {
        0% {
            transform: translateY(100vh) translateX(0);
            opacity: 0;
        }
        10% {
            opacity: 1;
        }
        90% {
            opacity: 1;
        }
        100% {
            transform: translateY(-100px) translateX(100px);
            opacity: 0;
        }
    }
    
    /* Cursor Glow Effect */
    #cursor-glow {
        position: fixed;
        width: 300px;
        height: 300px;
        border-radius: 50%;
        background: radial-gradient(circle, var(--glow) 0%, transparent 70%);
        pointer-events: none;
        z-index: 9999;
        opacity: 0;
        transition: opacity 0.3s ease;
        mix-blend-mode: screen;
    }
    </style>
    
    <div id="mesh-gradient">
        <div class="gradient-blob blob-1"></div>
        <div class="gradient-blob blob-2"></div>
        <div class="gradient-blob blob-3"></div>
    </div>
    
    <div id="particles"></div>
    <div id="cursor-glow"></div>
    
    <script>
    // Create particles
    const particlesContainer = document.getElementById('particles');
    for (let i = 0; i < 50; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 15 + 's';
        particle.style.animationDuration = (Math.random() * 10 + 10) + 's';
        particlesContainer.appendChild(particle);
    }
    
    // Cursor glow effect
    const cursorGlow = document.getElementById('cursor-glow');
    let mouseX = 0, mouseY = 0;
    let glowX = 0, glowY = 0;
    
    document.addEventListener('mousemove', (e) => {
        mouseX = e.clientX;
        mouseY = e.clientY;
        cursorGlow.style.opacity = '0.6';
    });
    
    document.addEventListener('mouseleave', () => {
        cursorGlow.style.opacity = '0';
    });
    
    function animateGlow() {
        glowX += (mouseX - glowX) * 0.1;
        glowY += (mouseY - glowY) * 0.1;
        cursorGlow.style.left = (glowX - 150) + 'px';
        cursorGlow.style.top = (glowY - 150) + 'px';
        requestAnimationFrame(animateGlow);
    }
    animateGlow();
    </script>
    """, height=0)


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Esssentiardo AI",
        page_icon="✨",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Inject custom UI
    inject_custom_ui()
    
    # Ultra-Premium CSS
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap');
        
        /* Global Styles */
        * {
            font-family: 'Inter', sans-serif !important;
        }
        
        .stApp {
            background: transparent !important;
        }
        
        .main .block-container {
            max-width: 1200px;
            padding: 3rem 2rem;
            position: relative;
            z-index: 1;
        }
        
        #MainMenu, footer, header, .stDeployButton {
            display: none !important;
        }
        
        /* Neon Text Effect */
        .neon-text {
            font-family: 'JetBrains Mono', monospace;
            font-size: 4rem;
            font-weight: 900;
            text-align: center;
            background: linear-gradient(90deg, #fff, #6366f1, #ec4899, #8b5cf6, #fff);
            background-size: 200% auto;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: neon-glow 3s linear infinite;
            text-shadow: 
                0 0 10px rgba(99, 102, 241, 0.5),
                0 0 20px rgba(99, 102, 241, 0.3),
                0 0 30px rgba(99, 102, 241, 0.2);
            letter-spacing: -2px;
            margin-bottom: 1rem;
        }
        
        @keyframes neon-glow {
            to { background-position: 200% center; }
        }
        
        .subtitle {
            text-align: center;
            color: rgba(255, 255, 255, 0.6);
            font-size: 1.3rem;
            font-weight: 300;
            margin-bottom: 4rem;
            letter-spacing: 2px;
        }
        
        /* Glass Cards with Neon Border */
        .glass-card {
            background: rgba(10, 10, 15, 0.6);
            backdrop-filter: blur(20px) saturate(180%);
            border: 2px solid transparent;
            border-radius: 32px;
            padding: 3.5rem;
            position: relative;
            overflow: hidden;
            transition: all 0.6s cubic-bezier(0.23, 1, 0.32, 1);
            box-shadow: 
                0 20px 60px rgba(0, 0, 0, 0.5),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
        }
        
        .glass-card::before {
            content: '';
            position: absolute;
            top: -2px;
            left: -2px;
            right: -2px;
            bottom: -2px;
            background: linear-gradient(45deg, #6366f1, #ec4899, #8b5cf6, #6366f1);
            background-size: 300% 300%;
            border-radius: 32px;
            z-index: -1;
            opacity: 0;
            transition: opacity 0.6s ease;
            animation: gradient-rotate 4s linear infinite;
        }
        
        @keyframes gradient-rotate {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        .glass-card:hover::before {
            opacity: 1;
        }
        
        .glass-card:hover {
            transform: translateY(-12px) scale(1.02);
            box-shadow: 
                0 30px 80px rgba(99, 102, 241, 0.4),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
        }
        
        /* Premium Buttons */
        .stButton > button {
            width: 100%;
            padding: 1.25rem 2.5rem;
            font-family: 'JetBrains Mono', monospace !important;
            font-weight: 700;
            font-size: 1.1rem;
            letter-spacing: 1px;
            border-radius: 20px;
            border: none;
            position: relative;
            overflow: hidden;
            transition: all 0.4s cubic-bezier(0.23, 1, 0.32, 1);
            text-transform: uppercase;
        }
        
        div.stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #ec4899 100%);
            background-size: 200% 200%;
            color: white;
            box-shadow: 
                0 15px 40px rgba(99, 102, 241, 0.5),
                0 0 20px rgba(99, 102, 241, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
            animation: button-glow 3s ease infinite;
        }
        
        @keyframes button-glow {
            0%, 100% { 
                background-position: 0% 50%;
                box-shadow: 
                    0 15px 40px rgba(99, 102, 241, 0.5),
                    0 0 20px rgba(99, 102, 241, 0.3);
            }
            50% { 
                background-position: 100% 50%;
                box-shadow: 
                    0 15px 40px rgba(236, 72, 153, 0.5),
                    0 0 30px rgba(236, 72, 153, 0.4);
            }
        }
        
        div.stButton > button[kind="primary"]:hover {
            transform: translateY(-4px) scale(1.03);
            box-shadow: 
                0 25px 60px rgba(99, 102, 241, 0.7),
                0 0 40px rgba(99, 102, 241, 0.5),
                inset 0 1px 0 rgba(255, 255, 255, 0.3);
        }
        
        div.stButton > button[kind="secondary"] {
            background: rgba(10, 10, 15, 0.6);
            backdrop-filter: blur(10px);
            color: #fff;
            border: 2px solid rgba(99, 102, 241, 0.5);
        }
        
        div.stButton > button[kind="secondary"]:hover {
            background: rgba(99, 102, 241, 0.2);
            border-color: #6366f1;
            transform: translateY(-3px);
            box-shadow: 0 15px 40px rgba(99, 102, 241, 0.4);
        }
        
        /* Card Content */
        .card-icon {
            width: 100px;
            height: 100px;
            margin: 0 auto 2rem;
            filter: drop-shadow(0 10px 40px rgba(99, 102, 241, 0.6));
            animation: icon-float 4s ease-in-out infinite;
        }
        
        @keyframes icon-float {
            0%, 100% { 
                transform: translateY(0) rotate(0deg);
            }
            50% { 
                transform: translateY(-20px) rotate(10deg);
            }
        }
        
        .card-title {
            font-family: 'JetBrains Mono', monospace;
            font-size: 2.5rem;
            font-weight: 800;
            text-align: center;
            margin-bottom: 1.5rem;
            background: linear-gradient(135deg, #fff, #6366f1);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -1px;
        }
        
        .card-desc {
            color: rgba(255, 255, 255, 0.7);
            font-size: 1.15rem;
            line-height: 1.8;
            text-align: center;
            margin-bottom: 3rem;
        }
        
        /* Chat Messages */
        .chat-container {
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem 0;
        }
        
        .message-bubble {
            padding: 1.5rem 2rem;
            border-radius: 24px;
            margin: 1rem 0;
            max-width: 80%;
            line-height: 1.7;
            font-size: 1.05rem;
            animation: message-appear 0.5s cubic-bezier(0.23, 1, 0.32, 1);
            position: relative;
        }
        
        @keyframes message-appear {
            from {
                opacity: 0;
                transform: translateY(30px) scale(0.95);
            }
            to {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }
        
        .user-message {
            background: linear-gradient(135deg, #6366f1, #8b5cf6);
            color: white;
            margin-left: auto;
            border-radius: 24px 24px 4px 24px;
            box-shadow: 
                0 15px 40px rgba(99, 102, 241, 0.4),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
        }
        
        .assistant-message {
            background: rgba(10, 10, 15, 0.8);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(99, 102, 241, 0.3);
            color: rgba(255, 255, 255, 0.9);
            margin-right: auto;
            border-radius: 24px 24px 24px 4px;
            box-shadow: 0 15px 40px rgba(0, 0, 0, 0.5);
        }
        
        /* Typing Indicator */
        .typing-container {
            display: flex;
            gap: 10px;
            padding: 1.5rem 2rem;
            background: rgba(10, 10, 15, 0.8);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(99, 102, 241, 0.3);
            border-radius: 24px 24px 24px 4px;
            width: fit-content;
        }
        
        .typing-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: linear-gradient(135deg, #6366f1, #8b5cf6);
            animation: typing-bounce 1.4s infinite ease-in-out;
            box-shadow: 0 0 10px rgba(99, 102, 241, 0.5);
        }
        
        .typing-dot:nth-child(1) { animation-delay: -0.32s; }
        .typing-dot:nth-child(2) { animation-delay: -0.16s; }
        
        @keyframes typing-bounce {
            0%, 60%, 100% {
                transform: translateY(0) scale(0.8);
                opacity: 0.5;
            }
            30% {
                transform: translateY(-15px) scale(1.2);
                opacity: 1;
            }
        }
        
        /* Chat Input */
        .stChatInput > div {
            background: rgba(10, 10, 15, 0.8) !important;
            backdrop-filter: blur(20px) !important;
            border: 2px solid rgba(99, 102, 241, 0.3) !important;
            border-radius: 24px !important;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3) !important;
        }
        
        .stChatInput input {
            color: #fff !important;
            font-size: 1.05rem !important;
        }
        
        .stChatInput input::placeholder {
            color: rgba(255, 255, 255, 0.4) !important;
        }
        
        /* Construction Page */
        .construction-container {
            text-align: center;
            padding: 5rem 2rem;
        }
        
        .construction-icon {
            width: 150px;
            height: 150px;
            margin: 0 auto 3rem;
            opacity: 0.4;
            filter: drop-shadow(0 10px 40px rgba(99, 102, 241, 0.3));
            animation: icon-float 4s ease-in-out infinite;
        }
        
        .construction-title {
            font-family: 'JetBrains Mono', monospace;
            font-size: 3.5rem;
            font-weight: 900;
            margin-bottom: 2rem;
            background: linear-gradient(135deg, #fff, #6366f1);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .construction-text {
            color: rgba(255, 255, 255, 0.6);
            font-size: 1.3rem;
            max-width: 600px;
            margin: 0 auto 4rem;
            line-height: 1.8;
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .neon-text {
                font-size: 2.5rem;
            }
            .glass-card {
                padding: 2rem;
            }
            .message-bubble {
                max-width: 95%;
            }
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Validate environment variables
    if not ASSISTANT_ID:
        st.error("✕ Error: ASSISTANT_ID no está configurado en .env")
        st.stop()
    
    if not MAKE_WEBHOOK_URL:
        st.warning("⚠ Advertencia: MAKE_WEBHOOK_URL no está configurado")
    
    # Initialize session state
    initialize_session_state()
    
    if "chat_mode" not in st.session_state:
        st.session_state.chat_mode = None

    # MODE SELECTION
    if st.session_state.chat_mode is None:
        st.markdown("""
            <h1 class='neon-text'>ESSSENTIARDO AI</h1>
            <p class='subtitle'>SELECCIONA TU EXPERIENCIA</p>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2, gap="large")
        
        with col1:
            st.markdown("""
                <div class='glass-card'>
                    <svg class="card-icon" viewBox="0 0 24 24" fill="none" stroke="url(#grad1)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <defs>
                            <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
                                <stop offset="0%" style="stop-color:#6366f1"/>
                                <stop offset="100%" style="stop-color:#8b5cf6"/>
                            </linearGradient>
                        </defs>
                        <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"></path>
                    </svg>
                    <div class='card-title'>MODO DIRECTO</div>
                    <div class='card-desc'>
                        Respuestas ultrarrápidas y precisas. Sin rodeos, directo al punto. Máxima eficiencia.
                    </div>
                </div>
            """, unsafe_allow_html=True)
            if st.button("ACTIVAR", use_container_width=True, type="primary", key="btn_directo"):
                st.session_state.chat_mode = "esssentiardo"
                st.rerun()
                
        with col2:
            st.markdown("""
                <div class='glass-card'>
                    <svg class="card-icon" viewBox="0 0 24 24" fill="none" stroke="url(#grad2)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <defs>
                            <linearGradient id="grad2" x1="0%" y1="0%" x2="100%" y2="100%">
                                <stop offset="0%" style="stop-color:#8b5cf6"/>
                                <stop offset="100%" style="stop-color:#ec4899"/>
                            </linearGradient>
                        </defs>
                        <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"></path>
                    </svg>
                    <div class='card-title'>MODO EMPÁTICO</div>
                    <div class='card-desc'>
                        Experiencia cálida y personalizada. Respuestas detalladas con empatía y comprensión.
                    </div>
                </div>
            """, unsafe_allow_html=True)
            if st.button("ACTIVAR", use_container_width=True, type="secondary", key="btn_empatico"):
                st.session_state.chat_mode = "clarissse"
                st.rerun()
        return

    # CLARISSSE MODE
    if st.session_state.chat_mode == "clarissse":
        st.markdown("""
            <div class='construction-container'>
                <svg class="construction-icon" viewBox="0 0 24 24" fill="none" stroke="rgba(99, 102, 241, 0.4)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"></path>
                </svg>
                <h2 class='construction-title'>EN CONSTRUCCIÓN</h2>
                <p class='construction-text'>
                    Estamos perfeccionando cada detalle para ofrecerte la mejor experiencia empática. Algo extraordinario está por llegar.
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("← VOLVER AL MENÚ", type="secondary", use_container_width=True, key="btn_volver"):
                st.session_state.chat_mode = None
                st.rerun()
        return

    # CHAT MODE
    chat_html = '<div class="chat-container">'
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        
        if role == "user":
            chat_html += f'<div class="message-bubble user-message">{content}</div>'
        else:
            chat_html += f'<div class="message-bubble assistant-message">{content}</div>'
            
    chat_html += '</div>'
    st.markdown(chat_html, unsafe_allow_html=True)
    
    if prompt := st.chat_input("Escribe tu mensaje..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()
    
    if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
        with st.empty():
            st.markdown("""
                <div class="typing-container">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            """, unsafe_allow_html=True)
            
            response = process_message_with_ui(st.session_state.thread_id, st.session_state.messages[-1]["content"])
            
            if response:
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()
            else:
                error_msg = "Lo siento, no pude procesar tu mensaje. Por favor, intenta de nuevo."
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
                st.rerun()


if __name__ == "__main__":
    main()
