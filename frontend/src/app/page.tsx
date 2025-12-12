'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'

export default function Home() {
  const router = useRouter()
  const [hoveredAgent, setHoveredAgent] = useState<string | null>(null)

  const handleSelectAgent = (agent: string) => {
    router.push(`/chat?agent=${agent}`)
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-[#0D0D0D] via-[#1a1a1a] to-[#0D0D0D] flex flex-col p-4">
      {/* Hero Section */}
      <div className="flex-1 flex flex-col items-center justify-center max-w-6xl mx-auto w-full">
        {/* Header */}
        <div className="mb-16 text-center w-full">
          {/* Logo */}
          <div className="inline-block mb-12">
            <div className="flex items-center justify-center gap-3">
              <div className="w-14 h-14 rounded-lg bg-gradient-to-br from-[#41B3BF] to-[#58A6A6] flex items-center justify-center hover:shadow-lg hover:shadow-[#41B3BF]/30 transition-all duration-300">
                <svg className="w-7 h-7 text-[#0D0D0D]" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <span className="text-4xl font-bold text-white tracking-tight">EsssentIA</span>
            </div>
          </div>

          {/* Main Title */}
          <h1 className="text-5xl md:text-6xl font-bold text-white mb-6 tracking-tight">
            Portal de Agentes IA
          </h1>
          <p className="text-xl text-[#58A6A6] mb-4 font-light">
            El primer portal donde tu marca personal se ve… y se siente.
          </p>
          <p className="text-lg text-[#B6F2EC] max-w-3xl mx-auto leading-relaxed mb-8">
            Bienvenid@ al espacio donde la claridad deja huella y el branding vuelve a tener alma. Aquí no veniste a buscar fórmulas: veniste a descubrir tu verdad.
          </p>
        </div>

        {/* Choice Section */}
        <div className="mb-16 text-center max-w-2xl">
          <h2 className="text-2xl text-white mb-6 font-light">
            ¿Cómo prefieres ver el reflejo de tu marca?
          </h2>
          <p className="text-[#B6F2EC]/80 text-lg mb-2">
            Con brutal honestidad, o con empatía elegante?
          </p>
          <p className="text-[#58A6A6] font-light">
            Ambos caminos llevan a tu verdad.
          </p>
        </div>

        {/* Agents Grid */}
        <div className="grid md:grid-cols-2 gap-10 w-full max-w-5xl mb-16">
          {/* Esssio Card */}
          <div 
            className="relative group cursor-pointer h-full"
            onMouseEnter={() => setHoveredAgent('Esssio')}
            onMouseLeave={() => setHoveredAgent(null)}
            onClick={() => handleSelectAgent('Esssio')}
          >
            <div className={`absolute inset-0 bg-gradient-to-br from-[#58A6A6] to-[#41B3BF] rounded-2xl opacity-0 group-hover:opacity-10 transition-opacity duration-500 blur-2xl`}></div>
            
            <div className="relative bg-[#323232]/50 border border-[#41B3BF]/20 group-hover:border-[#41B3BF]/50 rounded-2xl p-10 h-full transition-all duration-500 hover:shadow-2xl hover:shadow-[#41B3BF]/10 backdrop-blur-sm">
              <div className="flex flex-col h-full">
                {/* Icon */}
                <div className="mb-8">
                  <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-[#41B3BF]/20 to-[#58A6A6]/20 border border-[#41B3BF]/30 flex items-center justify-center group-hover:scale-110 transition-transform duration-300 mb-6">
                    <svg className="w-8 h-8 text-[#41B3BF]" fill="none" stroke="currentColor" strokeWidth="1.5" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                  </div>
                  <h2 className="text-3xl font-bold text-white mb-2">Esssio</h2>
                  <p className="text-[#41B3BF] font-medium text-sm">Sarcástico · Directo · Juguetón</p>
                </div>

                {/* Description */}
                <p className="text-[#B6F2EC]/80 leading-relaxed mb-6 flex-grow text-sm">
                  Aquí no hay filtros, ni rodeos. Prepárate para escuchar lo que necesitas, aunque duela un poquito. Porque, a veces, la claridad arde antes de iluminar.
                </p>

                {/* Button */}
                <button className="w-full bg-gradient-to-r from-[#41B3BF] to-[#58A6A6] hover:from-[#58A6A6] hover:to-[#41B3BF] text-[#0D0D0D] font-bold py-4 px-6 rounded-lg transition-all duration-300 transform group-hover:scale-105 active:scale-95 shadow-lg hover:shadow-[#41B3BF]/40 text-lg">
                  DIME LAS COSAS AL CHILE
                </button>

                {/* Subtext */}
                <p className="text-[#58A6A6] text-xs mt-3 font-light italic">
                  No te ofendas, pero tu marca lo necesita.
                </p>
              </div>
            </div>
          </div>

          {/* Clarissse Card */}
          <div 
            className="relative group cursor-pointer h-full"
            onMouseEnter={() => setHoveredAgent('Clarissse')}
            onMouseLeave={() => setHoveredAgent(null)}
            onClick={() => handleSelectAgent('Clarissse')}
          >
            <div className={`absolute inset-0 bg-gradient-to-br from-[#41B3BF] to-[#58A6A6] rounded-2xl opacity-0 group-hover:opacity-10 transition-opacity duration-500 blur-2xl`}></div>
            
            <div className="relative bg-[#323232]/50 border border-[#58A6A6]/20 group-hover:border-[#58A6A6]/50 rounded-2xl p-10 h-full transition-all duration-500 hover:shadow-2xl hover:shadow-[#58A6A6]/10 backdrop-blur-sm">
              <div className="flex flex-col h-full">
                {/* Icon */}
                <div className="mb-8">
                  <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-[#58A6A6]/20 to-[#41B3BF]/20 border border-[#58A6A6]/30 flex items-center justify-center group-hover:scale-110 transition-transform duration-300 mb-6">
                    <svg className="w-8 h-8 text-[#58A6A6]" fill="none" stroke="currentColor" strokeWidth="1.5" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M14.828 14.828a4 4 0 01-5.656 0M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <h2 className="text-3xl font-bold text-white mb-2">Clarissse</h2>
                  <p className="text-[#58A6A6] font-medium text-sm">Refinada · Empática · Impecable</p>
                </div>

                {/* Description */}
                <p className="text-[#B6F2EC]/80 leading-relaxed mb-6 flex-grow text-sm">
                  Si prefieres una mirada cálida, elegante y empática, aquí vas a encontrar guía y claridad sin perder el toque humano. Tu esencia, pulida y celebrada.
                </p>

                {/* Button */}
                <button className="w-full bg-gradient-to-r from-[#58A6A6] to-[#41B3BF] hover:from-[#41B3BF] hover:to-[#58A6A6] text-[#0D0D0D] font-bold py-4 px-6 rounded-lg transition-all duration-300 transform group-hover:scale-105 active:scale-95 shadow-lg hover:shadow-[#58A6A6]/40 text-lg">
                  TRÁTAME BONITO
                </button>

                {/* Subtext */}
                <p className="text-[#58A6A6] text-xs mt-3 font-light italic">
                  Te lo prometo: aquí nadie te va a regañar… sólo inspirar.
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Info Section */}
        <div className="max-w-4xl mx-auto mb-16 w-full">
          <h3 className="text-2xl font-bold text-white mb-8 text-center">
            ¿Qué te espera en este portal?
          </h3>

          <div className="space-y-6 bg-[#323232]/30 border border-[#41B3BF]/10 rounded-2xl p-10 backdrop-blur-sm">
            <div className="flex gap-4">
              <div className="w-1.5 h-1.5 rounded-full bg-[#41B3BF] flex-shrink-0 mt-2"></div>
              <div>
                <h4 className="text-[#B6F2EC] font-semibold mb-2">Un diagnóstico 100% personalizado</h4>
                <p className="text-[#B6F2EC]/70 text-sm">
                  Nada de tests genéricos: aquí la experiencia se adapta a tu energía y tu mood. La claridad es real, y el autodescubrimiento es inevitable.
                </p>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="w-1.5 h-1.5 rounded-full bg-[#41B3BF] flex-shrink-0 mt-2"></div>
              <div>
                <h4 className="text-[#B6F2EC] font-semibold mb-2">Cada respuesta te revela algo de ti y de tu marca</h4>
                <p className="text-[#B6F2EC]/70 text-sm">
                  Algunas verdades pican, otras acarician, todas te transforman.
                </p>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="w-1.5 h-1.5 rounded-full bg-[#41B3BF] flex-shrink-0 mt-2"></div>
              <div>
                <h4 className="text-[#B6F2EC] font-semibold mb-2">Saber exactamente dónde estás y cómo crecer</h4>
                <p className="text-[#B6F2EC]/70 text-sm">
                  Porque lo invisible importa, pero también merece ser visto.
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Why Two Guides */}
        <div className="max-w-4xl mx-auto w-full mb-16">
          <h3 className="text-2xl font-bold text-white mb-8 text-center">
            ¿Por qué dos guías?
          </h3>

          <p className="text-[#B6F2EC]/80 text-center mb-6 leading-relaxed">
            Sabemos que la claridad tiene más de una forma:
          </p>

          <div className="grid md:grid-cols-2 gap-6">
            <div className="bg-[#323232]/30 border border-[#41B3BF]/10 rounded-xl p-6 backdrop-blur-sm">
              <p className="text-[#B6F2EC] font-semibold mb-2">Hay quien necesita</p>
              <p className="text-[#B6F2EC]/70 text-sm">
                un "wake up call" sin anestesia.
              </p>
            </div>
            <div className="bg-[#323232]/30 border border-[#41B3BF]/10 rounded-xl p-6 backdrop-blur-sm">
              <p className="text-[#B6F2EC] font-semibold mb-2">Hay quien florece</p>
              <p className="text-[#B6F2EC]/70 text-sm">
                con inspiración y comprensión profunda.
              </p>
            </div>
          </div>

          <p className="text-[#58A6A6] text-center mt-8 font-light">
            Por eso, tú eliges cómo vivir el viaje.
          </p>
        </div>

        {/* CTA Final */}
        <div className="max-w-3xl mx-auto text-center w-full mb-12">
          <h3 className="text-3xl font-bold text-white mb-4">
            ¿Listo para conocerte de verdad?
          </h3>
          <p className="text-[#B6F2EC]/80 text-lg leading-relaxed">
            Elige tu guía, respira hondo y prepárate.
          </p>
          <p className="text-[#58A6A6] font-light mt-2">
            Aquí la claridad no se grita… se revela.
          </p>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-[#323232] py-8 px-4 text-center">
        <p className="text-[#58A6A6] text-sm font-light mb-2">
          Tu marca es única. Tu camino a la claridad también.
        </p>
        <p className="text-[#B6F2EC]/50 text-xs">
          Powered by Esssentia™ – Forjando marcas con sentido.
        </p>
      </footer>
    </main>
  )
}
