'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Image from 'next/image'
import { LeadCaptureModal } from '@/components/LeadCaptureModal'

export default function Home() {
  const router = useRouter()
  const [hoveredAgent, setHoveredAgent] = useState<string | null>(null)
  const [showModal, setShowModal] = useState(true)

  const handleSelectAgent = (agent: string) => {
    router.push(`/chat?agent=${agent}`)
  }

  return (
    <>
      {showModal && <LeadCaptureModal onComplete={() => setShowModal(false)} />}
      <main className="min-h-screen bg-gradient-to-br from-[#0D0D0D] via-[#1a1a1a] to-[#0D0D0D] flex flex-col p-3 md:p-4">

      {/* Partner Logos Header */}
      <header className="w-full flex items-center justify-center gap-4 md:gap-8 py-3 md:py-4 mb-2 md:mb-4 border-b border-white/5 flex-wrap">
        {[
          { src: '/datagen.png', alt: 'Datagen', href: 'https://datagen.mx' },
          { src: '/aitordarkistade.png', alt: 'Aitor Darkista de', href: 'https://aitordarkistade.com' },
          { src: '/gplosaldemexico.png', alt: 'Glosal México', href: 'https://www.glosaldemexico.com/' },
          { src: '/postenstudios.png', alt: 'Posten Studios', href: 'https://postenstudios.com' },
          { src: '/esssentia.png', alt: 'Esssentia Personal Brand', href: 'https://esssentia.com' },
        ].map(({ src, alt, href }) => (
          <a
            key={alt}
            href={href}
            title={alt}
            target="_blank"
            rel="noopener noreferrer"
            className="relative h-8 md:h-10 w-24 md:w-32 opacity-70 hover:opacity-100 transition-all duration-300 hover:scale-105 hover:drop-shadow-[0_0_8px_rgba(65,179,191,0.5)] grayscale hover:grayscale-0 cursor-pointer"
          >
            <Image
              src={src}
              alt={alt}
              fill
              className="object-contain"
              sizes="(max-width: 768px) 96px, 128px"
            />
          </a>
        ))}
      </header>
      {/* Hero Section - Optimized for Mobile */}
      <div className="flex-1 flex flex-col items-center justify-center max-w-6xl mx-auto w-full">
        {/* Header - Compact on Mobile */}
        <div className="mb-4 md:mb-16 text-center w-full">
          {/* Logo - Smaller on Mobile */}
          <div className="inline-block mb-4 md:mb-12">
            <div className="flex items-center justify-center gap-2 md:gap-3">
              <div className="w-10 md:w-14 h-10 md:h-14 rounded-lg bg-gradient-to-br from-[#41B3BF] to-[#58A6A6] flex items-center justify-center hover:shadow-lg hover:shadow-[#41B3BF]/30 transition-all duration-300">
                <svg className="w-5 md:w-7 h-5 md:h-7 text-[#0D0D0D]" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <span className="text-2xl md:text-4xl font-bold text-white tracking-tight">EsssentIA</span>
            </div>
          </div>

          {/* Main Title - Responsive sizing */}
          <h1 className="text-3xl md:text-6xl font-bold text-white mb-3 md:mb-6 tracking-tight">
            Portal de Agentes IA
          </h1>
          <p className="text-sm md:text-xl text-[#58A6A6] mb-2 md:mb-4 font-light">
            Tu marca se ve… y se siente.
          </p>
          <p className="text-xs md:text-lg text-[#B6F2EC] max-w-3xl mx-auto leading-relaxed mb-3 md:mb-8 hidden md:block">
            Bienvenid@ al espacio donde la claridad deja huella y el branding vuelve a tener alma.
          </p>
        </div>

        {/* Choice Section - Hidden on Mobile */}
        <div className="mb-4 md:mb-16 text-center max-w-2xl hidden md:block">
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

        {/* Agents Grid - Compact on Mobile */}
        <div className="grid md:grid-cols-2 gap-3 md:gap-10 w-full max-w-5xl mb-4 md:mb-16">
          {/* Esssio Card */}
          <div 
            className="relative group cursor-pointer h-full"
            onMouseEnter={() => setHoveredAgent('Esssio')}
            onMouseLeave={() => setHoveredAgent(null)}
            onClick={() => handleSelectAgent('Esssio')}
          >
            <div className={`absolute inset-0 bg-gradient-to-br from-[#58A6A6] to-[#41B3BF] rounded-2xl opacity-0 group-hover:opacity-10 transition-opacity duration-500 blur-2xl hidden md:block`}></div>
            
            <div className="relative bg-[#323232]/50 border border-[#41B3BF]/20 group-hover:border-[#41B3BF]/50 rounded-xl md:rounded-2xl p-5 md:p-10 h-full transition-all duration-500 hover:shadow-2xl hover:shadow-[#41B3BF]/10 backdrop-blur-sm">
              <div className="flex flex-col h-full">
                {/* Icon */}
                <div className="mb-4 md:mb-8">
                  <div className="w-12 md:w-16 h-12 md:h-16 rounded-lg md:rounded-xl bg-gradient-to-br from-[#41B3BF]/20 to-[#58A6A6]/20 border border-[#41B3BF]/30 flex items-center justify-center group-hover:scale-110 transition-transform duration-300 mb-3 md:mb-6">
                    <svg className="w-6 md:w-8 h-6 md:h-8 text-[#41B3BF]" fill="none" stroke="currentColor" strokeWidth="1.5" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                  </div>
                  <h2 className="text-xl md:text-3xl font-bold text-white mb-1 md:mb-2">Esssio</h2>
                  <p className="text-[#41B3BF] font-medium text-xs md:text-sm">Sarcástico · Directo · Juguetón</p>
                </div>

                {/* Description */}
                <p className="text-[#B6F2EC]/80 leading-relaxed mb-4 md:mb-6 flex-grow text-xs md:text-sm">
                  Aquí no hay filtros. Prepárate para escuchar lo que necesitas, aunque duela.
                </p>

                {/* Button */}
                <button className="w-full bg-gradient-to-r from-[#41B3BF] to-[#58A6A6] hover:from-[#58A6A6] hover:to-[#41B3BF] text-[#0D0D0D] font-bold py-3 md:py-4 px-6 rounded-lg transition-all duration-300 transform group-hover:scale-105 active:scale-95 shadow-lg hover:shadow-[#41B3BF]/40 text-sm md:text-lg">
                  DIME LAS COSAS AL CHILE
                </button>

                {/* Subtext */}
                <p className="text-[#58A6A6] text-xs mt-2 md:mt-3 font-light italic hidden md:block">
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
            <div className={`absolute inset-0 bg-gradient-to-br from-[#41B3BF] to-[#58A6A6] rounded-2xl opacity-0 group-hover:opacity-10 transition-opacity duration-500 blur-2xl hidden md:block`}></div>
            
            <div className="relative bg-[#323232]/50 border border-[#58A6A6]/20 group-hover:border-[#58A6A6]/50 rounded-xl md:rounded-2xl p-5 md:p-10 h-full transition-all duration-500 hover:shadow-2xl hover:shadow-[#58A6A6]/10 backdrop-blur-sm">
              <div className="flex flex-col h-full">
                {/* Icon */}
                <div className="mb-4 md:mb-8">
                  <div className="w-12 md:w-16 h-12 md:h-16 rounded-lg md:rounded-xl bg-gradient-to-br from-[#58A6A6]/20 to-[#41B3BF]/20 border border-[#58A6A6]/30 flex items-center justify-center group-hover:scale-110 transition-transform duration-300 mb-3 md:mb-6">
                    <svg className="w-6 md:w-8 h-6 md:h-8 text-[#58A6A6]" fill="none" stroke="currentColor" strokeWidth="1.5" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M14.828 14.828a4 4 0 01-5.656 0M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <h2 className="text-xl md:text-3xl font-bold text-white mb-1 md:mb-2">Clarissse</h2>
                  <p className="text-[#58A6A6] font-medium text-xs md:text-sm">Refinada · Empática · Impecable</p>
                </div>

                {/* Description */}
                <p className="text-[#B6F2EC]/80 leading-relaxed mb-4 md:mb-6 flex-grow text-xs md:text-sm">
                  Una mirada cálida, elegante y empática. Tu esencia, pulida y celebrada.
                </p>

                {/* Button */}
                <button className="w-full bg-gradient-to-r from-[#58A6A6] to-[#41B3BF] hover:from-[#41B3BF] hover:to-[#58A6A6] text-[#0D0D0D] font-bold py-3 md:py-4 px-6 rounded-lg transition-all duration-300 transform group-hover:scale-105 active:scale-95 shadow-lg hover:shadow-[#58A6A6]/40 text-sm md:text-lg">
                  TRÁTAME BONITO
                </button>

                {/* Subtext */}
                <p className="text-[#58A6A6] text-xs mt-2 md:mt-3 font-light italic hidden md:block">
                  Aquí nadie te va a regañar… sólo inspirar.
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Info Section - Hidden on Mobile, shown on tablet+ */}
        <div className="max-w-4xl mx-auto mb-8 md:mb-16 w-full hidden md:block">
          <h3 className="text-2xl font-bold text-white mb-8 text-center">
            ¿Qué te espera en este portal?
          </h3>

          <div className="space-y-6 bg-[#323232]/30 border border-[#41B3BF]/10 rounded-2xl p-10 backdrop-blur-sm">
            <div className="flex gap-4">
              <div className="w-1.5 h-1.5 rounded-full bg-[#41B3BF] flex-shrink-0 mt-2"></div>
              <div>
                <h4 className="text-[#B6F2EC] font-semibold mb-2">Un diagnóstico 100% personalizado</h4>
                <p className="text-[#B6F2EC]/70 text-sm">
                  Nada de tests genéricos: aquí la experiencia se adapta a tu energía y tu mood.
                </p>
              </div>
            </div>

            <div className="flex gap-4">
              <div className="w-1.5 h-1.5 rounded-full bg-[#41B3BF] flex-shrink-0 mt-2"></div>
              <div>
                <h4 className="text-[#B6F2EC] font-semibold mb-2">Cada respuesta te revela algo de ti</h4>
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

        {/* Why Two Guides - Hidden on Mobile */}
        <div className="max-w-4xl mx-auto w-full mb-8 md:mb-16 hidden md:block">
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

        {/* CTA Final - Hidden on Mobile */}
        <div className="max-w-3xl mx-auto text-center w-full mb-4 md:mb-12 hidden md:block">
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

      {/* Footer - Compact on Mobile */}
      <footer className="border-t border-[#323232] py-4 md:py-8 px-3 md:px-4 text-center">
        <p className="text-[#58A6A6] text-xs md:text-sm font-light mb-1 md:mb-2">
          Tu marca es única. Tu camino a la claridad también.
        </p>
        <p className="text-[#B6F2EC]/50 text-xs">
          Powered by Datagen
        </p>
      </footer>
    </main>
    </>
  )
}
