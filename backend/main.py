# -*- coding: utf-8 -*-
"""
API REST para los agentes de IA
Punto de entrada del servidor FastAPI
Con seguridad reforzada
"""
import sys
import os
import logging
from datetime import datetime

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException, status, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import uuid

# Configurar logging de seguridad
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("[STARTUP] Iniciando main.py", file=sys.stderr)
sys.stderr.flush()

# ============= PYDANTIC MODELS =============

class SelectAgentRequest(BaseModel):
    """Solicitud para seleccionar un agente"""
    agent: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Nombre del agente: Esssio o Clarissse"
    )
    
    @field_validator('agent')
    @classmethod
    def validate_agent_format(cls, v):
        """Validar formato del nombre del agente"""
        if not v.strip():
            raise ValueError("Agent name cannot be empty")
        return v.strip()

class SelectAgentResponse(BaseModel):
    """Respuesta al seleccionar un agente"""
    session_id: str
    agent: str
    welcome_message: str

class MessageRequest(BaseModel):
    """Solicitud para enviar un mensaje"""
    session_id: str = Field(..., min_length=36, max_length=36)
    message: str = Field(..., min_length=1, max_length=5000)
    
    @field_validator('message')
    @classmethod
    def validate_message_content(cls, v):
        """Validar contenido del mensaje"""
        if not v.strip():
            raise ValueError("Message cannot be empty")
        return v.strip()

class MessageResponse(BaseModel):
    """Respuesta del agente"""
    response: str

class UserDataRequest(BaseModel):
    """Datos del usuario para finalizar conversación"""
    session_id: str = Field(..., min_length=36, max_length=36)
    nombre: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=100)
    telefono: str = Field(..., min_length=7, max_length=20)
    
    @field_validator('nombre')
    @classmethod
    def validate_nombre(cls, v):
        if not v.strip():
            raise ValueError("Nombre no puede estar vacío")
        return v.strip()
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        if '@' not in v or '.' not in v:
            raise ValueError("Email inválido")
        return v.strip()
    
    @field_validator('telefono')
    @classmethod
    def validate_telefono(cls, v):
        # Remover espacios y caracteres especiales comunes
        clean = ''.join(filter(lambda x: x.isdigit() or x in '+-', v))
        if len(clean) < 7:
            raise ValueError("Teléfono debe tener al menos 7 dígitos")
        return clean

class EndConversationRequest(BaseModel):
    """Solicitud para finalizar conversación - extrae datos automáticamente"""
    session_id: str = Field(..., min_length=36, max_length=36)

class ConversationEndResponse(BaseModel):
    """Respuesta al finalizar conversación"""
    status: str
    make_sent: bool
    message: str


class HealthResponse(BaseModel):
    """Respuesta del health check"""
    status: str
    timestamp: str

class TestWebhookResponse(BaseModel):
    """Respuesta de la prueba de webhook"""
    status: str
    webhook_url: str
    payload_sent: dict
    make_response: str

# ============= IMPORT AGENTS Y SECURITY =============

from agents.config import ESSSIO_CONFIG, CLARISSSE_CONFIG
from agents.common import (
    process_message_chainlit, 
    client, 
    get_initial_agent_message,
    get_all_conversation_messages,
    send_to_make_webhook,
    extract_user_data_from_conversation
)
from utils import (
    create_session, 
    get_session, 
    is_valid_agent,
    SecurityValidator,
    SecurityHeaders,
)
from api.routes import router as api_router

# ============= CONFIG =============

ADMIN_API_KEY = os.getenv("ADMIN_API_KEY")

def get_allowed_origins():
    origins_env = os.getenv("ALLOWED_ORIGINS", "*")
    origins = [o.strip() for o in origins_env.split(",") if o.strip()]
    return ["*"] if origins == ["*"] or not origins else origins

def require_admin(x_api_key: Optional[str] = Header(None)):
    """Valida token admin para endpoints sensibles."""
    if not ADMIN_API_KEY:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Admin API key not configured")
    if x_api_key != ADMIN_API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin token")
    return True

# ============= FASTAPI APP =============

app = FastAPI(
    title="Webhook MCP API",
    description="API REST para agentes de IA (Esssio y Clarissse) - SEGURO",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS middleware - Permitir cualquier origen temporalmente para debug
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Agregar headers de seguridad
@app.middleware("http")
async def add_security_headers(request, call_next):
    """Middleware para agregar headers de seguridad"""
    # No procesar OPTIONS requests (CORS preflight) en este middleware
    if request.method == "OPTIONS":
        return await call_next(request)
    
    response = await call_next(request)
    
    # Agregar headers de seguridad solo si no existen
    security_headers = SecurityHeaders.get_security_headers()
    for header, value in security_headers.items():
        # No sobrescribir headers de CORS
        if not header.startswith('Access-Control'):
            response.headers[header] = value
    
    return response

app.include_router(api_router)

print("[STARTUP] CORS configurado con restricciones", file=sys.stderr)
sys.stderr.flush()

# ============= ENDPOINTS =============

@app.get("/api/health", response_model=HealthResponse)
async def health():
    """Verificar que el servidor está activo"""
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/diagnostic")
async def diagnostic(_admin_ok: bool = Depends(require_admin)):
    """Endpoint de diagnóstico: verifica configuración de agentes"""
    try:
        return {
            "status": "ok",
            "environment": {
                "OPENAI_API_KEY": "✓" if os.getenv("OPENAI_API_KEY") else "✗ NOT SET",
                "ASSISTANT_ID_ESSSIO": os.getenv("ASSISTANT_ID_ESSSIO", "✗ NOT SET"),
                "ASSISTANT_ID_CLARISSSE": os.getenv("ASSISTANT_ID_CLARISSSE", "✗ NOT SET"),
                "MAKE_WEBHOOK_URL": "✓" if os.getenv("MAKE_WEBHOOK_URL") else "✗ NOT SET",
            },
            "agents": {
                "esssio": {
                    "name": ESSSIO_CONFIG.name,
                    "assistant_id": ESSSIO_CONFIG.assistant_id,
                    "has_id": bool(ESSSIO_CONFIG.assistant_id and ESSSIO_CONFIG.assistant_id != "asst_default")
                },
                "clarissse": {
                    "name": CLARISSSE_CONFIG.name,
                    "assistant_id": CLARISSSE_CONFIG.assistant_id,
                    "has_id": bool(CLARISSSE_CONFIG.assistant_id and CLARISSSE_CONFIG.assistant_id != "asst_default")
                }
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@app.get("/api/test-webhook")
async def test_webhook(agent: str = "esssio", _admin_ok: bool = Depends(require_admin)):
    """
    Endpoint de prueba: envía datos predefinidos a Make.com webhook
    Útil para verificar que la integración funciona correctamente
    
    Parámetros:
    - agent: "esssio" (default) o "clarissse"
    
    Ejemplo:
    - GET /api/test-webhook?agent=esssio
    - GET /api/test-webhook?agent=clarissse
    """
    try:
        agent_lower = agent.lower()
        
        # Datos de prueba para Esssio
        if agent_lower == "esssio":
            test_data = {
                "user_name": "Juan Pérez García",
                "user_email": "juan.perez@example.com",
                "user_phone": "+34 666 123 456",
                "agent_name": "Esssio",
                "thread_id": "test_thread_esssio_12345",
                "conversation_text": "[ASSISTANT]: ¡Ey! Soy Esssio. Dime las cosas al chile y nos vamos a entender perfecto. ¿Qué llevas? 😏\n[USER]: Hola Esssio, me llamo Juan Pérez García\n[ASSISTANT]: ¡Dale! ¿Y cuál es tu email, compa?\n[USER]: Mi email es juan.perez@example.com\n[ASSISTANT]: Perfecto, y ¿cuál es tu número de teléfono?\n[USER]: +34 666 123 456\n[ASSISTANT]: Claro, gracias por los datos. Ahora te voy a ayudar con lo que necesites.",
                "message_count": 6,
                "conversation_data": [
                    {"role": "assistant", "content": "¡Ey! Soy Esssio. Dime las cosas al chile y nos vamos a entender perfecto. ¿Qué llevas? 😏", "timestamp": "2025-12-12T10:00:00"},
                    {"role": "user", "content": "Hola Esssio, me llamo Juan Pérez García", "timestamp": "2025-12-12T10:00:30"},
                    {"role": "assistant", "content": "¡Dale! ¿Y cuál es tu email, compa?", "timestamp": "2025-12-12T10:01:00"},
                    {"role": "user", "content": "Mi email es juan.perez@example.com", "timestamp": "2025-12-12T10:01:30"},
                    {"role": "assistant", "content": "Perfecto, y ¿cuál es tu número de teléfono?", "timestamp": "2025-12-12T10:02:00"},
                    {"role": "user", "content": "+34 666 123 456", "timestamp": "2025-12-12T10:02:30"}
                ],
                "timestamp": datetime.now().isoformat()
            }
        
        # Datos de prueba para Clarissse
        elif agent_lower == "clarissse":
            test_data = {
                "user_name": "María González López",
                "user_email": "maria.gonzalez@example.com",
                "user_phone": "+34 777 456 789",
                "agent_name": "Clarissse",
                "thread_id": "test_thread_clarissse_12345",
                "conversation_text": "[ASSISTANT]: Buenos días. Soy Clarissse. Trátame bonito y juntas crearemos algo hermoso. ¿En qué te puedo ayudar? 💫\n[USER]: Hola Clarissse, soy María González López\n[ASSISTANT]: Encantada de conocerte, María. ¿Cuál es tu correo electrónico?\n[USER]: maria.gonzalez@example.com\n[ASSISTANT]: Hermoso, y ¿cuál es tu número de teléfono para poder contactarte?\n[USER]: +34 777 456 789\n[ASSISTANT]: Perfecto, María. Tengo todos tus datos. Ahora podemos continuar con tu solicitud.",
                "message_count": 6,
                "conversation_data": [
                    {"role": "assistant", "content": "Buenos días. Soy Clarissse. Trátame bonito y juntas crearemos algo hermoso. ¿En qué te puedo ayudar? 💫", "timestamp": "2025-12-12T11:00:00"},
                    {"role": "user", "content": "Hola Clarissse, soy María González López", "timestamp": "2025-12-12T11:00:30"},
                    {"role": "assistant", "content": "Encantada de conocerte, María. ¿Cuál es tu correo electrónico?", "timestamp": "2025-12-12T11:01:00"},
                    {"role": "user", "content": "maria.gonzalez@example.com", "timestamp": "2025-12-12T11:01:30"},
                    {"role": "assistant", "content": "Hermoso, y ¿cuál es tu número de teléfono para poder contactarte?", "timestamp": "2025-12-12T11:02:00"},
                    {"role": "user", "content": "+34 777 456 789", "timestamp": "2025-12-12T11:02:30"}
                ],
                "timestamp": datetime.now().isoformat()
            }
        
        else:
            return {
                "status": "error",
                "webhook_url": "INVALID_AGENT",
                "payload_sent": {},
                "make_response": f"Agent '{agent}' not found. Use 'esssio' or 'clarissse'"
            }
        
        make_webhook_url = os.getenv("MAKE_WEBHOOK_URL")
        
        if not make_webhook_url:
            logger.warning("[TEST] Make.com webhook not configured")
            return {
                "status": "error",
                "webhook_url": "NOT_CONFIGURED",
                "payload_sent": test_data,
                "make_response": "Make.com webhook URL not configured in environment variables"
            }
        
        # Enviar a Make.com
        logger.info(f"[TEST] Enviando datos de prueba para {test_data['agent_name']} a Make webhook")
        
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.post(make_webhook_url, json=test_data, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                response_text = await resp.text()
                
                logger.info(f"[TEST] Respuesta de Make: HTTP {resp.status}")
                
                return {
                    "status": "success" if resp.status in [200, 201, 202] else "error",
                    "webhook_url": make_webhook_url,
                    "payload_sent": test_data,
                    "make_response": f"HTTP {resp.status}: {response_text}"
                }
    
    except Exception as e:
        logger.error(f"[TEST ERROR] {str(e)}")
        return {
            "status": "error",
            "webhook_url": os.getenv("MAKE_WEBHOOK_URL", "NOT_CONFIGURED"),
            "payload_sent": {},
            "make_response": f"Error: {str(e)}"
        }

@app.post("/api/select-agent", response_model=SelectAgentResponse)
async def select_agent(request: SelectAgentRequest):
    """Selecciona un agente e inicializa una sesión"""
    try:
        agent = request.agent
        
        # Validar agente con SecurityValidator
        agent = SecurityValidator.validate_agent(agent)
        logger.info(f"[API] Agente seleccionado: {agent}")
        
        # Obtener configuración
        config = ESSSIO_CONFIG if agent == 'Esssio' else CLARISSSE_CONFIG
        assistant_id = config.assistant_id
        
        # Crear thread
        thread = await client.beta.threads.create()
        session_id = str(uuid.uuid4())
        
        # Guardar sesión
        create_session(session_id, agent, thread.id, assistant_id, config)
        logger.info(f"[API] Sesión creada: {session_id}")
        
        # Obtener primer mensaje del asistente (basado en su prompt en OpenAI Platform)
        welcome_msg = await get_initial_agent_message(thread.id, assistant_id)
        logger.info(f"[API] Primer mensaje del asistente obtenido para {agent}")
        
        return {
            'session_id': session_id,
            'agent': agent,
            'welcome_message': welcome_msg,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[ERROR select-agent] {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al seleccionar agente"
        )

@app.post("/api/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """Procesa un mensaje del usuario"""
    try:
        session_id = request.session_id
        message = request.message
        
        # Validar session_id
        session_id = SecurityValidator.validate_session_id(session_id)
        
        # Validar y sanitizar mensaje
        message = SecurityValidator.validate_message(message)
        
        # Obtener sesión
        session = get_session(session_id)
        if not session:
            logger.warning(f"[API] Sesión no encontrada: {session_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session not found or expired"
            )
        
        # Procesar mensaje
        response = await process_message_chainlit(
            thread_id=session['thread_id'],
            assistant_id=session['assistant_id'],
            message=message,
            agent_name=session['agent'],
            config=session['config']
        )
        
        logger.info(f"[API] Respuesta generada para sesión: {session_id}")
        
        return {"response": response}
        
    except HTTPException:
        raise
    except Exception as e:
        error_detail = str(e)
        logger.error(f"[ERROR chat] {error_detail}")
        # Log más detallado del error
        import traceback
        logger.error(f"[ERROR chat] Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error procesando mensaje: {error_detail}"
        )

@app.post("/api/end-conversation", response_model=ConversationEndResponse)
async def end_conversation(request: EndConversationRequest):
    """
    Finaliza la conversación.
    - Extrae automáticamente nombre, email y teléfono del historial
    - Envía TODO a Make.com (Make se encarga del resto)
    """
    try:
        session_id = request.session_id
        
        # Validar session_id
        session_id = SecurityValidator.validate_session_id(session_id)
        
        # Obtener sesión
        session = get_session(session_id)
        if not session:
            logger.warning(f"[API] Sesión no encontrada: {session_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session not found or expired"
            )
        
        logger.info(f"[API] Finalizando conversación: {session_id}")
        
        # Obtener historial de conversación
        conversation = await get_all_conversation_messages(session['thread_id'])
        logger.info(f"[API] Conversación obtenida: {len(conversation)} mensajes")
        
        # Extraer datos del usuario automáticamente de la conversación
        user_data = await extract_user_data_from_conversation(conversation)
        logger.info(f"[API] Datos extraídos - Nombre: {user_data.get('nombre')}, Email: {user_data.get('email')}, Teléfono: {user_data.get('telefono')}")
        
        # Si la extracción falla, llenamos con valores por defecto para NO perder el lead
        if not any([user_data.get('nombre'), user_data.get('email'), user_data.get('telefono')]):
            logger.warning(f"[API] Extracción fallida, enviando raw data a Make para revisión manual")
            user_data = {
                "nombre": "No Detectado - Revisar Chat",
                "email": "no_detectado@revision.com",
                "telefono": ""
            }
        
        # Enviar TODO a Make.com (una sola llamada)
        make_result = await send_to_make_webhook(
            user_data=user_data,
            conversation=conversation,
            agent_name=session['agent'],
            thread_id=session['thread_id']
        )
        make_sent = make_result.get('status') == 'success'
        logger.info(f"[API] Make.com - {make_result.get('status')}: {make_result.get('message')}")
        
        return {
            'status': 'completed' if make_sent else 'warning',
            'make_sent': make_sent,
            'message': f"Conversación finalizada. Make webhook: {'✓' if make_sent else '✗'}"

        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[ERROR end-conversation] {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error finalizando conversación"
        )


# ============= ROOT =============

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Webhook MCP API",
        "version": "1.0.0",
        "docs": "/api/docs"
    }

# ============= ERROR HANDLERS =============

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"detail": str(exc)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        log_level="info"
    )

