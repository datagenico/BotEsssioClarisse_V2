# OpenAI Assistant - Chainlit Application

Aplicación de chat con OpenAI Assistant usando Chainlit. Diseñado con estructura modular para facilitar deployment y mantenimiento.

## 🚀 Características

- ✅ Interacción con OpenAI Assistant API (SDK v1.0+)
- ✅ Interfaz de chat moderna con Chainlit
- ✅ Manejo completo del ciclo de vida del Run (async polling)
- ✅ Soporte para Function Calling (`enviar_lead_make`)
- ✅ Integración con webhooks de Make.com
- ✅ UI personalizada con tema oscuro
- ✅ Feedback visual durante ejecución de funciones

## 📋 Requisitos

- Python 3.8+
- Cuenta de OpenAI con acceso a Assistants API
- Assistant ID configurado en OpenAI
- (Opcional) Webhook URL de Make.com

## 🔧 Instalación

1. **Clonar o descargar el proyecto**

2. **Instalar dependencias:**

```bash
pip install -r requirements.txt
```

3. **Configurar variables de entorno:**

```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# Editar .env con tus credenciales
```

Edita el archivo `.env` con tus valores:

```env
OPENAI_API_KEY=sk-proj-tu-api-key-aqui
ASSISTANT_ID=asst_tu-assistant-id-aqui
MAKE_WEBHOOK_URL=https://hook.us1.make.com/tu-webhook-url-aqui
```

## 🎯 Uso

### Aplicación Web (Chainlit) - Recomendado

Ejecutar la interfaz web interactiva:

```bash
chainlit run app_chainlit.py -w
```

Esto abrirá automáticamente tu navegador en `http://localhost:8000` con una interfaz de chat moderna.

**Características de la UI:**

- 💬 Chat interactivo con diseño premium
- 🔄 Sesiones persistentes por usuario
- 📊 Feedback visual cuando se ejecutan funciones (Steps)
- 🎨 Tema oscuro personalizado con colores de marca
- ℹ️ Información de Thread ID al iniciar sesión
- ⚡ Respuestas en tiempo real con WebSockets

### Opción Alternativa: Terminal (CLI)

Si prefieres usar la terminal, el script CLI original sigue disponible:

```bash
python main.py
```

### Flujo de conversación

1. Al abrir la aplicación, se crea automáticamente un nuevo Thread
2. Escribe tus mensajes en el chat
3. El asistente procesa y responde
4. Si el asistente llama a `enviar_lead_make`:
   - Se muestra un Step con los datos que se enviarán
   - Se envían los datos a Make.com
   - El asistente recibe confirmación y continúa
5. El historial se mantiene durante toda la sesión

### Ejemplo de interacción

```
Usuario: Hola, quiero información sobre el producto

Asistente: ¡Hola! Claro, con gusto te ayudo...

Usuario: Me llamo Juan Pérez, mi email es juan@example.com

[Step: 🔧 Ejecutando función]
Llamando a `enviar_lead_make` con:
{
  "nombre": "Juan",
  "apellido": "Pérez",
  "email": "juan@example.com",
  "resultado_analisis": "Usuario interesado en producto"
}

Asistente: Perfecto Juan, he registrado tu información...
```

## 🏗️ Estructura del Código

### Archivos principales

- **`app_chainlit.py`**: Aplicación principal de Chainlit

  - `@cl.on_chat_start`: Inicializa sesión y crea thread
  - `@cl.on_message`: Maneja mensajes del usuario
  - `process_message_chainlit()`: Procesa mensajes con OpenAI Assistant
  - `handle_tool_call()`: Maneja function calling
  - `wait_for_run_completion()`: Polling asíncrono del estado del Run

- **`main.py`**: Lógica core reutilizable (CLI)

  - Versión síncrona para testing en terminal
  - Misma lógica de procesamiento

- **`chainlit.md`**: Página de bienvenida del chat

- **`.chainlit/config.toml`**: Configuración de UI y tema

### Migración desde Streamlit

Este proyecto fue migrado desde Streamlit a Chainlit. La versión anterior (`app.py`) se mantiene como referencia, pero **se recomienda usar `app_chainlit.py`**.

**Ventajas de Chainlit:**

- Framework diseñado específicamente para chat con IA
- Mejor manejo de sesiones y conversaciones
- Streaming nativo de respuestas
- Menos código boilerplate
- Deployment más sencillo

## 🔍 Function Calling

El script soporta la función `enviar_lead_make` que:

1. Extrae: `nombre`, `apellido`, `email`, `resultado_analisis`
2. Envía POST a `MAKE_WEBHOOK_URL`
3. Retorna el resultado al asistente

### Configurar la función en OpenAI

En tu Assistant en OpenAI, define la función:

```json
{
  "name": "enviar_lead_make",
  "description": "Envía información de un lead a Make.com",
  "parameters": {
    "type": "object",
    "properties": {
      "nombre": {
        "type": "string",
        "description": "Nombre del lead"
      },
      "apellido": {
        "type": "string",
        "description": "Apellido del lead"
      },
      "email": {
        "type": "string",
        "description": "Email del lead"
      },
      "resultado_analisis": {
        "type": "string",
        "description": "Análisis o notas sobre el lead"
      }
    },
    "required": ["nombre", "email"]
  }
}
```

## 📝 Logs y Debugging

Chainlit proporciona logs detallados en la consola:

- 🚀 Thread creado al iniciar sesión
- ⏳ Estado del Run durante procesamiento
- ✅ Run completado
- 🔧 Funciones ejecutadas (visible en Steps)
- 📤 Datos enviados a webhooks
- ✅/❌ Resultado de operaciones

## ⚠️ Notas

- Cada sesión de usuario crea un nuevo Thread
- Los Threads no se eliminan automáticamente (puedes hacerlo manualmente en OpenAI)
- El timeout del polling es de 60 segundos por defecto
- Si `MAKE_WEBHOOK_URL` no está configurado, el script funcionará pero fallará al llamar la función

## 🐛 Troubleshooting

**Error: ASSISTANT_ID no está configurado**

- Verifica que el archivo `.env` existe y tiene el `ASSISTANT_ID` correcto

**Error al enviar datos a Make**

- Verifica que `MAKE_WEBHOOK_URL` es correcta
- Verifica que el webhook de Make está activo
- Revisa los logs en consola para ver el código de error HTTP

**El asistente no responde**

- Verifica que tu `OPENAI_API_KEY` es válida
- Verifica que tienes créditos en tu cuenta de OpenAI
- Revisa que el `ASSISTANT_ID` existe y está activo

**Chainlit no se inicia**

- Asegúrate de haber instalado las dependencias: `pip install -r requirements.txt`
- Verifica que estás usando Python 3.8 o superior

## 🚀 Deployment

Chainlit se puede deployar en:

- **Chainlit Cloud** (más fácil, hosting oficial)
- **Docker** (cualquier plataforma)
- **Railway/Render** (con configuración adicional)

Para deployment, consulta la [documentación oficial de Chainlit](https://docs.chainlit.io/deployment/overview).

## 📄 Licencia

Este proyecto es de código abierto para uso personal y educativo.
