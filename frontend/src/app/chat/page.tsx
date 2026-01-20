'use client'

import { Suspense, useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'next/navigation'
import { selectAgent, sendMessage, endConversation } from '@/lib/api'
import { useRouter } from 'next/navigation'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

interface Message {
  id: string
  type: 'user' | 'agent'
  content: string
  timestamp: Date
  agent?: string
  isTyping?: boolean
}

function validateAgent(agent: string): boolean {
  const validAgents = ['Esssio', 'Clarissse']
  return validAgents.includes(agent)
}

function sanitizeMessage(message: string): string {
  const div = document.createElement('div')
  div.textContent = message
  return div.innerHTML
}

function validateSessionId(sessionId: string): boolean {
  const uuidRegex = /^[a-f0-9\-]{36}$/i
  return uuidRegex.test(sessionId)
}

function ChatContent() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const agentParam = searchParams.get('agent') || 'Esssio'
  
  const agent = validateAgent(agentParam) ? agentParam : 'Esssio'
  
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState<string>('')
  const [connected, setConnected] = useState(false)
  const [error, setError] = useState<string>('')
  const [isInitializing, setIsInitializing] = useState(true)
  const [isEndingConversation, setIsEndingConversation] = useState(false)
  const [conversationEnded, setConversationEnded] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  // Inicialización
  useEffect(() => {
    const initializeChat = async () => {
      try {
        setIsInitializing(true)
        setError('')
        const data = await selectAgent(agent as 'Esssio' | 'Clarissse')
        
        if (!validateSessionId(data.session_id)) {
          throw new Error('Invalid session ID received')
        }
        
        setSessionId(data.session_id)
        const sanitizedWelcome = sanitizeMessage(data.welcome_message)
        const welcomeMsgId = `welcome-${Date.now()}`
        
        setMessages([{
          id: welcomeMsgId,
          type: 'agent',
          content: '',
          timestamp: new Date(),
          agent: agent,
          isTyping: true,
        }])

        // Animar el mensaje de bienvenida rápidamente
        let displayedText = ''
        const chars = sanitizedWelcome.split('')
        
        for (let i = 0; i < chars.length; i++) {
          displayedText += chars[i]
          setMessages(prev => 
            prev.map(msg => 
              msg.id === welcomeMsgId
                ? { ...msg, content: displayedText, isTyping: i < chars.length - 1 }
                : msg
            )
          )
          await new Promise(resolve => setTimeout(resolve, 1))
        }

        setConnected(true)
      } catch (error) {
        console.error('Error al inicializar:', error)
        setError('No se pudo conectar con el agente')
        setConnected(false)
      } finally {
        setIsInitializing(false)
      }
    }

    initializeChat()
  }, [agent])

  // Scroll automático
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Focus en input
  useEffect(() => {
    if (connected && inputRef.current && !isInitializing) {
      inputRef.current.focus()
    }
  }, [connected, isInitializing])

  // Auto-resize textarea
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto'
      inputRef.current.style.height = Math.min(inputRef.current.scrollHeight, 150) + 'px'
    }
  }, [input])

  // Handler para finalizar conversación automáticamente
  const handleConversationEnd = async () => {
    if (conversationEnded || !sessionId) {
      console.log('[AUTO-END] Ya finalizada o sin sesión')
      return
    }
    
    try {
      setIsEndingConversation(true)
      setConversationEnded(true)
      
      console.log('[AUTO-END] Señal detectada, finalizando conversación...')
      
      const result = await endConversation(sessionId)
      
      console.log('[AUTO-END] Resultado:', result)
      
      if (result.make_sent) {
        // Mostrar mensaje de éxito al usuario
        const successMsg: Message = {
          id: `system-${Date.now()}`,
          type: 'agent',
          content: '✓ Conversación finalizada. Tus datos han sido enviados exitosamente.',
          timestamp: new Date(),
          agent: agent,
        }
        setMessages(prev => [...prev, successMsg])
      } else {
        console.warn('[AUTO-END] Advertencia:', result.message)
        // Mostrar advertencia al usuario
        const warningMsg: Message = {
          id: `system-${Date.now()}`,
          type: 'agent',
          content: `⚠️ ${result.message}`,
          timestamp: new Date(),
          agent: agent,
        }
        setMessages(prev => [...prev, warningMsg])
      }
      
    } catch (error) {
      console.error('[AUTO-END] Error:', error)
      const errorMessage = error instanceof Error ? error.message : 'Error al finalizar conversación'
      setError(errorMessage)
    } finally {
      setIsEndingConversation(false)
    }
  }

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!input.trim() || !connected || !sessionId || isLoading) return

    if (!validateSessionId(sessionId)) {
      setError('Sesión inválida')
      return
    }

    const userMessage = input.trim()
    const sanitizedMessage = sanitizeMessage(userMessage)

    const userMsg: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: sanitizedMessage,
      timestamp: new Date(),
    }

    setMessages(prev => [...prev, userMsg])
    setInput('')
    setIsLoading(true)
    setError('')

    try {
      const response = await sendMessage(sessionId, userMessage)
      const sanitizedResponse = sanitizeMessage(response.response)

      // Detectar señal de finalización
      const FINISH_SIGNAL = '[CONVERSATION_FINISHED]'
      const hasFinishSignal = sanitizedResponse.includes(FINISH_SIGNAL)
      
      // Limpiar el mensaje para el usuario (remover señal)
      const cleanedResponse = hasFinishSignal 
        ? sanitizedResponse.replace(FINISH_SIGNAL, '').trim()
        : sanitizedResponse

      if (hasFinishSignal) {
        console.log('[SIGNAL] Señal de finalización detectada en mensaje del agente')
      }

      // Separar mensaje por "---" para crear múltiples globos
      const messageParts = cleanedResponse.split(/\n---\n/).map(part => part.trim()).filter(part => part.length > 0)
      
      // Si solo hay una parte, mostrar como antes
      if (messageParts.length === 1) {
        const agentMsgId = `agent-${Date.now()}`
        const agentMsg: Message = {
          id: agentMsgId,
          type: 'agent',
          content: '',
          timestamp: new Date(),
          agent: agent,
          isTyping: true,
        }

        setMessages(prev => [...prev, agentMsg])

        // Efecto de escritura letra por letra (con mensaje limpio)
        let displayedText = ''
        const chars = cleanedResponse.split('')
        
        for (let i = 0; i < chars.length; i++) {
          displayedText += chars[i]
          setMessages(prev => 
            prev.map(msg => 
              msg.id === agentMsgId
                ? { ...msg, content: displayedText, isTyping: i < chars.length - 1 }
                : msg
            )
          )
          await new Promise(resolve => setTimeout(resolve, 3)) // 3ms entre caracteres
        }
      } else {
        // Múltiples partes: crear un globo por cada parte
        for (let partIndex = 0; partIndex < messageParts.length; partIndex++) {
          const part = messageParts[partIndex]
          const agentMsgId = `agent-${Date.now()}-${partIndex}`
          
          const agentMsg: Message = {
            id: agentMsgId,
            type: 'agent',
            content: '',
            timestamp: new Date(),
            agent: agent,
            isTyping: true,
          }

          setMessages(prev => [...prev, agentMsg])

          // Efecto de escritura para esta parte
          let displayedText = ''
          const chars = part.split('')
          
          for (let i = 0; i < chars.length; i++) {
            displayedText += chars[i]
            setMessages(prev => 
              prev.map(msg => 
                msg.id === agentMsgId
                  ? { ...msg, content: displayedText, isTyping: i < chars.length - 1 }
                  : msg
              )
            )
            await new Promise(resolve => setTimeout(resolve, 3)) // 3ms entre caracteres
          }

          // Pequeña pausa entre globos
          if (partIndex < messageParts.length - 1) {
            await new Promise(resolve => setTimeout(resolve, 300))
          }
        }
      }

      // Si se detectó la señal, disparar finalización automática después de mostrar el mensaje
      if (hasFinishSignal) {
        console.log('[SIGNAL] Disparando finalización automática en 2 segundos...')
        setTimeout(() => {
          handleConversationEnd()
        }, 2000) // Esperar 2 segundos para que el usuario lea el mensaje
      }
    } catch (error) {
      console.error('Error al enviar mensaje:', error)
      const errorMessage = error instanceof Error ? error.message : 'Error al procesar el mensaje'
      setError(errorMessage)
    } finally {
      setIsLoading(false)
      inputRef.current?.focus()
    }
  }

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-[#0D0D0D] via-[#1a1a1a] to-[#0D0D0D]">
      {/* Header - Professional Elegant */}
      <div className="border-b border-[#323232] bg-[#0D0D0D]/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            {/* Back Button */}
            <button 
              onClick={() => {
                router.push('/')
              }}
              className="text-[#B6F2EC] hover:text-[#41B3BF] transition-colors p-2 hover:bg-[#323232] rounded-lg"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
              </svg>
            </button>
            
            {/* Divider */}
            <div className="border-l border-[#323232] pl-4">
              <h1 className="text-lg font-semibold text-white">
                {agent}
              </h1>
              <p className="text-xs text-[#58A6A6]">
                {agent === 'Esssio' ? 'Directo · Perspicaz' : 'Empático · Constructivo'}
              </p>
            </div>
          </div>

          {/* Status Badge */}
          <div className={`text-xs font-medium px-3 py-1.5 rounded-full flex items-center gap-2 ${
            isInitializing 
              ? 'bg-[#323232]/50 border border-[#58A6A6]/30 text-[#B6F2EC]' 
              : connected 
                ? 'bg-[#41B3BF]/10 border border-[#41B3BF]/30 text-[#41B3BF]' 
                : 'bg-red-500/10 border border-red-500/30 text-red-300'
          }`}>
            <span className={`w-2 h-2 rounded-full ${
              isInitializing 
                ? 'bg-[#58A6A6] animate-pulse' 
                : connected 
                  ? 'bg-[#41B3BF]' 
                  : 'bg-red-500'
            }`}></span>
            {isInitializing ? 'Conectando' : connected ? 'Conectado' : 'Desconectado'}
          </div>
        </div>
      </div>

      {/* Chat Messages Area */}
      <div className="flex-1 overflow-y-auto">
        <div className="max-w-4xl mx-auto w-full px-4 py-8">
          {isInitializing ? (
            <div className="flex flex-col items-center justify-center h-full gap-4">
              <div className="relative w-16 h-16">
                <div className="absolute inset-0 rounded-full border-2 border-[#323232] border-t-[#41B3BF] border-r-[#41B3BF] animate-spin"></div>
              </div>
              <p className="text-[#B6F2EC] text-sm">Inicializando conversación con {agent}...</p>
            </div>
          ) : (
            <div className="space-y-4">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'} animate-in fade-in slide-in-from-bottom-2 duration-300`}
                >
                  <div
                    className={`max-w-xs lg:max-w-md xl:max-w-lg px-4 py-3 rounded-2xl ${
                      message.type === 'user'
                        ? 'bg-[#323232] text-white rounded-br-none border border-[#41B3BF]/20 shadow-lg'
                        : 'bg-[#41B3BF]/10 border border-[#41B3BF]/30 text-[#B6F2EC] rounded-bl-none'
                    }`}
                  >
                    <div className="text-sm leading-relaxed break-words min-h-[1.2em] markdown-container">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        components={{
                          // Personalizamos las negritas para que coincidan con el diseño
                          strong: ({node, ...props}) => <span className="font-bold text-[#41B3BF]" {...props} />,
                          // Personalizamos párrafos para que no rompan el layout
                          p: ({node, ...props}) => <p className="mb-2 last:mb-0" {...props} />,
                          // Personalizamos listas
                          ul: ({node, ...props}) => <ul className="list-disc ml-4 mb-2" {...props} />,
                          ol: ({node, ...props}) => <ol className="list-decimal ml-4 mb-2" {...props} />,
                          // Personalizamos enlaces
                          a: ({node, ...props}) => <a className="text-[#41B3BF] hover:underline" target="_blank" rel="noopener noreferrer" {...props} />,
                        }}
                      >
                        {message.content}
                      </ReactMarkdown>
                      {message.isTyping && <span className="inline-block w-1.5 h-4 bg-[#41B3BF] ml-1 animate-pulse"></span>}
                    </div>
                    <div className={`text-xs mt-2 ${message.type === 'user' ? 'text-[#B6F2EC]/60' : 'text-[#41B3BF]/60'}`}>
                      {message.timestamp.toLocaleTimeString('es-ES', {
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </div>
                  </div>
                </div>
              ))}

              {isLoading && (
                <div className="flex justify-start animate-in fade-in duration-300">
                  <div className="px-4 py-3 rounded-2xl rounded-bl-none bg-[#41B3BF]/10 border border-[#41B3BF]/30">
                    <div className="flex gap-2">
                      <div className="w-2 h-2 rounded-full bg-[#41B3BF] animate-bounce" style={{animationDelay: '0ms'}}></div>
                      <div className="w-2 h-2 rounded-full bg-[#41B3BF] animate-bounce" style={{animationDelay: '150ms'}}></div>
                      <div className="w-2 h-2 rounded-full bg-[#41B3BF] animate-bounce" style={{animationDelay: '300ms'}}></div>
                    </div>
                  </div>
                </div>
              )}

              {/* Indicador de envío a Make.com */}
              {isEndingConversation && (
                <div className="flex justify-center my-4 animate-in fade-in duration-300">
                  <div className="bg-[#41B3BF]/10 border border-[#41B3BF]/30 text-[#41B3BF] px-4 py-3 rounded-lg text-sm flex items-center gap-3">
                    <div className="w-4 h-4 border-2 border-[#41B3BF] border-t-transparent rounded-full animate-spin"></div>
                    <span className="font-medium">Enviando reporte...</span>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="max-w-4xl mx-auto w-full px-4 mb-2">
          <div className="bg-red-500/10 border border-red-500/30 text-red-300 px-4 py-2 rounded-lg text-sm flex items-center gap-2 animate-in fade-in slide-in-from-top-2 duration-300">
            <svg className="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4m0 4v.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span>{error}</span>
          </div>
        </div>
      )}

      {/* Input Area - Professional Elegant */}
      <div className="border-t border-[#323232] bg-[#0D0D0D]/80 backdrop-blur-sm">
        <div className="max-w-4xl mx-auto w-full px-4 py-4">
          <form onSubmit={handleSendMessage} className="space-y-2">
            <div className="flex gap-3 items-end">
              <div className="flex-1">
                <textarea
                  ref={inputRef}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey && !isLoading && !isEndingConversation && connected && !isInitializing) {
                      e.preventDefault()
                      handleSendMessage(e as any)
                    }
                  }}
                  placeholder={isEndingConversation ? "Finalizando..." : connected ? `Mensaje para ${agent}...` : 'Conectando...'}
                  disabled={!connected || isLoading || isInitializing || isEndingConversation}
                  rows={1}
                  style={{ resize: 'none', minHeight: '48px', maxHeight: '150px' }}
                  className="w-full bg-[#323232] border border-[#41B3BF]/20 rounded-xl px-4 py-3 text-white placeholder-[#58A6A6] focus:outline-none focus:border-[#41B3BF]/50 focus:ring-1 focus:ring-[#41B3BF]/30 transition disabled:opacity-50 disabled:cursor-not-allowed overflow-y-auto leading-relaxed"
                />
              </div>
              <button
                type="submit"
                disabled={!connected || isLoading || !input.trim() || isInitializing || isEndingConversation}
                className="px-4 py-3 rounded-xl font-medium transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed hover:scale-105 active:scale-95 bg-gradient-to-r from-[#41B3BF] to-[#58A6A6] hover:from-[#58A6A6] hover:to-[#41B3BF] text-[#0D0D0D] shadow-lg hover:shadow-[#41B3BF]/30"
              >
                {isLoading ? (
                  <svg className="w-5 h-5 animate-spin" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                ) : (
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M12 19l9-7-9-7m0 0V5m0 7H3" />
                  </svg>
                )}
              </button>
            </div>
            <p className="text-xs text-[#58A6A6]">Enter para enviar · Shift+Enter para nueva línea</p>
            
            {/* Action Buttons - Sutiles y pequeños */}
            {connected && !isInitializing && (
              <div className="flex gap-2 justify-center mt-2 pt-2 border-t border-[#323232]/50">
                {/* Agendar Mini Sesión */}
                <a
                  href="https://api.esssentia.com/widget/booking/40jUTsF29HZduZ4WKKIJ"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-1 px-3 py-1.5 text-xs font-medium rounded-lg transition-all duration-200 hover:opacity-100 opacity-70 text-[#41B3BF] hover:bg-[#41B3BF]/10 border border-[#41B3BF]/30 hover:border-[#41B3BF]/60"
                >
                  <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M8 7V3m8 4V3m-9 8h18M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                  Agendar
                </a>

                {/* Confirmar Inscripción */}
                <a
                  href="https://landing.esssentia.com/fundadores-circle-gold"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-1 px-3 py-1.5 text-xs font-medium rounded-lg transition-all duration-200 hover:opacity-100 opacity-70 text-[#D4AF37] hover:bg-[#D4AF37]/10 border border-[#D4AF37]/30 hover:border-[#D4AF37]/60"
                >
                  <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                  </svg>
                  Inscripción
                </a>
              </div>
            )}
          </form>
        </div>
      </div>
    </div>
  )
}

export default function ChatPage() {
  return (
    <Suspense fallback={
      <div className="w-full h-screen bg-gradient-to-b from-[#0D0D0D] to-[#1a1a1a] flex items-center justify-center">
        <div className="text-[#41B3BF] text-lg">Cargando chat...</div>
      </div>
    }>
      <ChatContent />
    </Suspense>
  )
}
