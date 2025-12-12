/**
 * Cliente API para comunicación con el backend
 * Centraliza toda la lógica de llamadas al servidor
 */

// Detectar el host automáticamente para soportar tanto localhost como IP
const API_BASE = typeof window !== 'undefined' 
  ? `${window.location.protocol}//${window.location.hostname}:8000/api`
  : 'http://localhost:8000/api';

// Tipos
export interface SelectAgentRequest {
  agent: 'Esssio' | 'Clarissse';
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

/**
 * Verifica que el backend esté disponible
 */
export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`);
  if (!response.ok) {
    throw new Error('Backend no disponible');
  }
  return response.json();
}

/**
 * Selecciona un agente y obtiene el mensaje de bienvenida
 */
export async function selectAgent(
  agent: 'Esssio' | 'Clarissse'
): Promise<SelectAgentResponse> {
  const response = await fetch(`${API_BASE}/select-agent`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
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
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
      message,
    }),
  });

  if (!response.ok) {
    throw new Error(`Error al enviar mensaje: ${response.statusText}`);
  }

  return response.json();
}
