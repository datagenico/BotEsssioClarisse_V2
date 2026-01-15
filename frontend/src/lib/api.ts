/**
 * Cliente API para comunicación con el backend
 * Centraliza toda la lógica de llamadas al servidor
 */

// Detectar el URL del API automáticamente
// En producción, usa la URL de Cloud Run del backend
// En desarrollo, usa localhost
const API_BASE =
  typeof window !== "undefined"
    ? window.location.hostname === "localhost"
      ? "http://localhost:8000/api"
      : "https://webhook-mcp-backend-532021960097.us-central1.run.app/api"
    : "https://webhook-mcp-backend-532021960097.us-central1.run.app/api";

// Tipos
export interface SelectAgentRequest {
  agent: "Esssio" | "Clarissse";
}

export interface SelectAgentResponse {
  session_id: string;
  agent: string;
  welcome_message: string;
}

export interface MessageRequest {
  session_id: string;
  message: string;
}

export interface MessageResponse {
  response: string;
}

export interface HealthResponse {
  status: string;
  timestamp: string;
}

export interface EndConversationResponse {
  status: string;
  make_sent: boolean;
  message: string;
}

/**
 * Verifica que el backend esté disponible
 */
export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) {
    throw new Error("Backend no disponible");
  }
  return response.json();
}

/**
 * Selecciona un agente y obtiene el mensaje de bienvenida
 */
export async function selectAgent(
  agent: "Esssio" | "Clarissse"
): Promise<SelectAgentResponse> {
  const response = await fetch(`${API_BASE}/select-agent`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ agent }),
  });

  if (!response.ok) {
    throw new Error(`Error al seleccionar agente: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Envía un mensaje al agente y obtiene la respuesta
 */
export async function sendMessage(
  sessionId: string,
  message: string
): Promise<MessageResponse> {
  const response = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      session_id: sessionId,
      message,
    }),
  });

  if (!response.ok) {
    // Intentar obtener detalles del error del servidor
    let errorDetail = response.statusText;
    try {
      const errorData = await response.json();
      errorDetail = errorData.detail || errorData.message || errorDetail;
    } catch (e) {
      // Si no se puede parsear como JSON, usar el statusText
    }
    throw new Error(`Error al enviar mensaje: ${errorDetail}`);
  }

  return response.json();
}

/**
 * Finaliza la conversación y envía datos a Make.com
 */
export async function endConversation(
  sessionId: string
): Promise<EndConversationResponse> {
  const response = await fetch(`${API_BASE}/end-conversation`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
    }),
  });

  if (!response.ok) {
    let errorDetail = response.statusText;
    try {
      const errorData = await response.json();
      errorDetail = errorData.detail || errorData.message || errorDetail;
    } catch (e) {
      // Si no se puede parsear como JSON, usar el statusText
    }
    throw new Error(`Error al finalizar conversación: ${errorDetail}`);
  }

  return response.json();
}
