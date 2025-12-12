# Webhook MCP - Agentes de IA

Portal de selección de agentes de IA con dos personalidades distintas: **Esssio** (directo y sarcástico) y **Clarissse** (empático y refinado).

## 🏗️ Arquitectura Monorepo

```
webhook_mcp/
├── backend/                    # API REST (FastAPI + Python)
│   ├── agents/                # Módulo de agentes IA
│   │   ├── __init__.py       # Exports (ESSSIO_CONFIG, CLARISSSE_CONFIG)
│   │   ├── config.py         # Configuración de personalidades
│   │   └── common.py         # Lógica compartida (OpenAI, threading, tools)
│   ├── api/                  # Rutas REST y schemas
│   │   ├── __init__.py
│   │   ├── routes.py         # 3 endpoints (select-agent, chat, health)
│   │   └── schemas.py        # Modelos Pydantic (request/response)
│   ├── utils/                # Utilidades compartidas
│   │   └── __init__.py
│   ├── config.py             # Configuración global (dotenv)
│   ├── main.py               # Servidor FastAPI (punto de entrada)
│   ├── requirements.txt       # Dependencias Python
│   ├── .env                  # Variables secretas (git ignored)
│   └── .env.example          # Template de .env (seguro para git)
│
├── frontend/                  # App Next.js (React + TypeScript)
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx      # Landing - selector de agentes
│   │   │   ├── chat/page.tsx # Interface chat
│   │   │   └── layout.tsx    # Layout principal
│   │   ├── components/        # Componentes React reutilizables
│   │   └── lib/              # Utilidades (client API, helpers)
│   ├── Dockerfile            # Multi-stage build para producción
│   ├── package.json
│   ├── next.config.js
│   ├── tsconfig.json
│   └── public/               # Archivos estáticos
│
├── .env.template             # Template de variables (guía de setup)
├── README.md                 # Este archivo
├── ARCHITECTURE.md           # Documentación técnica detallada
├── SECURITY.md               # Guía de seguridad
├── SECURITY_CHECKLIST.md     # Checklist pre-producción
└── .gitignore               # Excludes .env, venv, node_modules, etc
```

## ✅ Requisitos Previos

- **Node.js 18+** (frontend)
- **Python 3.13+** (backend)
- **OpenAI API Key** con Assistants habilitados
- **2 Assistants creados** en OpenAI (Esssio y Clarissse)

## 🚀 Instalación Rápida

### Opción 1: Docker Compose (Recomendado - Una línea para todo)

```bash
# 1. Configurar variables de entorno
cp backend/.env.example backend/.env
# Editar backend/.env con tus credenciales OpenAI

# 2. Levanta backend + frontend en simultáneo
docker-compose up -d

# Backend en http://localhost:8000
# Frontend en http://localhost:3000

# Ver logs en tiempo real
docker-compose logs -f
```

**Parar contenedores:**
```bash
docker-compose down
```

### Opción 2: Instalación Manual (Desarrollo Local)

#### 1. Backend Setup

```bash
cd backend

# Crear ambiente virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar secretos
cp .env.example .env
# Editar .env con:
# - OPENAI_API_KEY
# - ASSISTANT_ID_ESSSIO
# - ASSISTANT_ID_CLARISSSE
```

#### 2. Frontend Setup

```bash
cd frontend

# Instalar dependencias
npm install

# (No se necesita .env para desarrollo local)
```

## 📱 Ejecución

### Con Docker Compose (Recomendado)

```bash
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar todo
docker-compose down
```

Luego accede a `http://localhost:3000`

### Sin Docker (Dos Terminales)

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Accede a `http://localhost:3000`

## 🔌 API REST Endpoints

Documentación OpenAPI en `http://localhost:8000/docs`

### 1. Health Check
```bash
curl http://localhost:8000/api/health
```

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2024-01-15T10:30:00"
}
```

### 2. Seleccionar Agente
```bash
curl -X POST http://localhost:8000/api/select-agent \
  -H "Content-Type: application/json" \
  -d '{"agent": "Esssio"}'
```

**Response:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "agent": "Esssio",
  "welcome_message": "Hey, soy Esssio... ¿qué necesitas?"
}
```

### 3. Enviar Mensaje
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "¿Cómo estás?"
  }'
```

**Response:**
```json
{
  "response": "Pues aquí, existiendo... ¿tú qué tal?"
}
```

## 🎭 Agentes

### Esssio
- **Personalidad**: Directo, sarcástico, humor irónico
- **Temperamento**: Desenfadado y burlón
- **Mejor para**: Conversaciones casuales, respuestas crudas
- **Ejemplo**: "Pregunta interesante... para alguien que no sabe nada"

### Clarissse
- **Personalidad**: Empático, profesional, refinado
- **Temperamento**: Sereno y considerado
- **Mejor para**: Soporte técnico, consultas serias, coaching
- **Ejemplo**: "Entiendo tu perspectiva. Permíteme ayudarte de forma constructiva..."

## 📚 Stack Tecnológico

| Capa | Tech | Versión |
|------|------|---------|
| **Frontend** | Next.js | 15.5.8 |
| | React | 19 |
| | TypeScript | 5.x |
| | Tailwind CSS | 3.x |
| | Socket.io-client | Latest |
| **Backend** | FastAPI | 0.100+ |
| | Uvicorn | 0.23+ |
| | Pydantic | 2.x |
| | Python | 3.13+ |
| **AI** | OpenAI | Assistants API |
| **Containers** | Docker | 24.0+ |
| | Docker Compose | 2.20+ |

## 🔐 Seguridad

- ✅ Secrets nunca en git (`.env` en `.gitignore`)
- ✅ `.env.example` seguro para compartir (sin valores reales)
- ✅ Backend valida variables requeridas al startup
- ✅ CORS configurado para puertos locales
- ✅ Pydantic valida entrada en todos los endpoints
- ✅ Session IDs con UUID (no predecibles)

## 📝 Variables de Entorno

Crear `backend/.env` (copia de `.env.example`):

```env
# REQUERIDOS
OPENAI_API_KEY=sk-proj-...                    # OpenAI API key
ASSISTANT_ID_ESSSIO=asst_...                 # ID Assistant Esssio
ASSISTANT_ID_CLARISSSE=asst_...              # ID Assistant Clarissse

# OPCIONALES
MAKE_WEBHOOK_URL=https://hook.make.com/...   # Make.com webhook
API_HOST=0.0.0.0                             # Host binding
API_PORT=8000                                 # Puerto API
API_DEBUG=False                               # Debug mode
CORS_ORIGINS=http://localhost:3000,...       # CORS allowed origins
```

## 🧪 Testing

### Test Backend Health
```bash
curl http://localhost:8000/api/health
# Esperado: {"status":"ok","timestamp":"..."}
```

### Test Selección de Agente
```bash
curl -X POST http://localhost:8000/api/select-agent \
  -H "Content-Type: application/json" \
  -d '{"agent":"Clarissse"}'
# Esperado: session_id + welcome_message
```

### Test Chat
```bash
# Usando session_id de respuesta anterior
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"...", "message":"Hola"}'
```

## 🐛 Troubleshooting

| Problema | Causa | Solución |
|----------|-------|----------|
| `Frontend no conecta con backend` | Backend no corre | `docker-compose up -d` o `python main.py` |
| `CORS error en navegador` | CORS_ORIGINS no incluye origen | Editar `backend/.env` |
| `OpenAI error 401` | API key inválida | Verificar `OPENAI_API_KEY` en `.env` |
| `Assistant not found` | ID incorrecto | Copiar IDs exactos de openai.com/assistants |
| `Port 8000 in use` | Otro proceso usa puerto | `docker-compose down` o cambiar API_PORT |
| `Port 3000 in use` | Otro proceso usa puerto | `docker-compose down` o cambiar en `package.json` |
| `Docker build fails` | Error en Dockerfile | Verificar `docker-compose logs` para detalles |

## 📦 Próximas Mejoras

- [ ] Integración Supabase (persistencia)
- [ ] Autenticación con JWT
- [ ] Historial guardado en BD
- [ ] WebSockets para real-time
- [ ] Métricas y logging
- [ ] Tests unitarios + e2e
- [ ] GitHub Actions CI/CD
- [ ] Deployment Vercel + Railway

## 📞 Soporte

- 📖 OpenAI Docs: https://platform.openai.com/docs/assistants
- 🔧 FastAPI: https://fastapi.tiangolo.com
- ⚛️ Next.js: https://nextjs.org/docs
- 🐳 Docker: https://docs.docker.com

## 📄 Licencia

MIT - Libre para usar y modificar
