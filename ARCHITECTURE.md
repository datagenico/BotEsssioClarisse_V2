# 📁 Estructura Organizada del Proyecto

## Overview

El proyecto sigue una arquitectura monorepo limpia con separación clara entre frontend (Next.js) y backend (FastAPI).

---

## 🗂️ Backend (C:\Proyectos\webhook_mcp\backend)

```
backend/
├── agents/                    # Módulo de agentes IA
│   ├── __init__.py           # Exporta ESSSIO_CONFIG, CLARISSSE_CONFIG
│   ├── config.py             # Personalidades de los agentes
│   ├── common.py             # Lógica compartida (OpenAI client, threading, tools)
│   └── __pycache__/
│
├── api/                       # Módulo de API REST
│   ├── __init__.py           # Exporta esquemas y router
│   ├── routes.py             # Definición de endpoints (3 rutas)
│   ├── schemas.py            # Modelos Pydantic (request/response)
│   └── __pycache__/
│
├── utils/                     # Utilidades compartidas
│   ├── __init__.py           # Exporta funciones útiles
│   ├── sessions.py           # Gestión de sesiones de usuario
│   └── __pycache__/
│
├── main.py                    # Punto de entrada (servidor FastAPI)
├── config.py                  # Configuración global
├── requirements.txt           # Dependencias Python
├── .env                       # Variables de entorno (git ignored)
├── .env.example               # Template de .env
└── __pycache__/
```

### Descripción de módulos backend:

- **agents/** - Integración con OpenAI Assistants API
  - Dos agentes con personalidades distintas
  - Manejo de threads y runs

- **api/** - REST API endpoints
  - GET /api/health
  - POST /api/select-agent
  - POST /api/chat

- **utils/** - Funciones auxiliares
  - Gestión de sesiones en memoria
  - Validación de agentes

- **main.py** - Aplicación FastAPI principal
  - Configuración CORS
  - Inicialización de Uvicorn
  - Endpoints consolidados

---

## 🎨 Frontend (C:\Proyectos\webhook_mcp\frontend)

```
frontend/
├── src/
│   ├── app/                   # Páginas Next.js (App Router)
│   │   ├── page.tsx          # Landing page - selector de agentes
│   │   ├── chat/
│   │   │   └── page.tsx      # Chat page - interfaz de conversación
│   │   ├── layout.tsx        # Layout raíz
│   │   └── globals.css       # Estilos globales
│   │
│   ├── components/            # Componentes React reutilizables
│   │   ├── index.ts          # Exporta todos los componentes
│   │   ├── Button.tsx        # Botón reutilizable
│   │   ├── Card.tsx          # Card reutilizable
│   │   └── [otros componentes]
│   │
│   └── lib/                   # Utilidades cliente
│       └── api.ts            # Cliente HTTP - llamadas al backend
│
├── Dockerfile                 # Multi-stage build para producción
├── package.json
├── next.config.js
├── tsconfig.json
├── tailwind.config.js
├── postcss.config.js
├── node_modules/
├── .next/                     # Build output
└── public/                    # Archivos estáticos
```

### Descripción de módulos frontend:

- **app/** - Páginas Next.js usando App Router
  - Landing: Selección de agente (Esssio / Clarissse)
  - Chat: Interfaz de conversación en tiempo real

- **components/** - Componentes reutilizables
  - Button - Botón parametrizable
  - Card - Tarjeta genérica
  - [Ampliable con más componentes]

- **lib/** - Lógica cliente
  - api.ts - Cliente HTTP con tipos TypeScript
    - `checkHealth()`
    - `selectAgent()`
    - `sendMessage()`

---

## 📄 Archivos de configuración (raíz)

```
webhook_mcp/
├── docker-compose.yml         # Orquestación local/producción
├── Dockerfile                 # Backend image
├── README.md                  # Documentación completa
├── QUICKSTART.md              # Setup en 5 minutos
├── DEVELOPMENT.md             # Roadmap de mejoras
├── PROJECT_SUMMARY.md         # Resumen ejecutivo
├── INSTRUCCIONES_FINALES.md   # Instrucciones de inicio
├── PRE_PRODUCCION_CHECKLIST.md # Checklist pre-deploy
├── COMPLETION.txt             # Informe de conclusión
├── .env.template              # Template general de variables
├── .gitignore                 # Exclusiones de git
├── verify.py                  # Script de verificación
├── .git/                      # Repositorio git
└── .venv/                     # Entorno virtual Python
```

---

## 🔄 Flujo de datos

```
[Usuario]
   ↓
[Frontend - localhost:3000]
   ├─ Landing (page.tsx)
   │   ├─ Llama selectAgent(agent)
   │   └─ Obtiene welcome_message
   │
   └─ Chat (chat/page.tsx)
       ├─ Llama sendMessage(session_id, message)
       └─ Recibe response del agente

   ↓ HTTP (lib/api.ts)

[Backend - localhost:8000]
   ├─ main.py
   │   ├─ GET /api/health → HealthResponse
   │   ├─ POST /api/select-agent → SelectAgentResponse
   │   └─ POST /api/chat → MessageResponse
   │
   ├─ api/routes.py (definición de endpoints)
   ├─ api/schemas.py (modelos Pydantic)
   │
   └─ agents/
       ├─ config.py (personalidades)
       └─ common.py (OpenAI client)
```

---

## ✅ Ventajas de esta organización

1. **Separación clara** - Frontend y backend son módulos independientes
2. **Escalabilidad** - Fácil agregar nuevos componentes, agents, endpoints
3. **Reutilización** - Componentes y funciones compartidas bien organizadas
4. **Type safety** - TypeScript en frontend, type hints en backend
5. **Mantenibilidad** - Código modular y bien documentado
6. **Testing** - Fácil de testear módulos individuales

---

## 🚀 Comandos rápidos

### Desarrollo

```bash
# Terminal 1: Backend
cd backend
python main.py

# Terminal 2: Frontend
cd frontend
npm run dev
```

### Producción

```bash
# Con Docker Compose
docker-compose up -d
```

### Verificación

```bash
# Check backend
curl http://localhost:8000/api/health

# Check frontend
open http://localhost:3000
```

---

*Última actualización: 11 de diciembre de 2025*
