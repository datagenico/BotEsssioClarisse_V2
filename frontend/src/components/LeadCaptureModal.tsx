'use client'

import { useState, useRef, useEffect } from 'react'
import * as Flags from 'country-flag-icons/react/3x2'

type FlagCode = keyof typeof Flags

function FlagIcon({ code, className }: { code: string; className?: string }) {
  const Flag = Flags[code as FlagCode]
  if (!Flag) return null
  return <Flag className={className} />
}

interface Country {
  code: string
  dialCode: string
  name: string
}

const COUNTRIES: Country[] = [
  { code: 'MX', dialCode: '+52', name: 'México' },
  { code: 'US', dialCode: '+1', name: 'EE.UU.' },
  { code: 'CA', dialCode: '+1', name: 'Canadá' },
  { code: 'ES', dialCode: '+34', name: 'España' },
  { code: 'AR', dialCode: '+54', name: 'Argentina' },
  { code: 'CO', dialCode: '+57', name: 'Colombia' },
  { code: 'CL', dialCode: '+56', name: 'Chile' },
  { code: 'PE', dialCode: '+51', name: 'Perú' },
  { code: 'VE', dialCode: '+58', name: 'Venezuela' },
  { code: 'EC', dialCode: '+593', name: 'Ecuador' },
  { code: 'GT', dialCode: '+502', name: 'Guatemala' },
  { code: 'BO', dialCode: '+591', name: 'Bolivia' },
  { code: 'DO', dialCode: '+1809', name: 'R. Dominicana' },
  { code: 'HN', dialCode: '+504', name: 'Honduras' },
  { code: 'PY', dialCode: '+595', name: 'Paraguay' },
  { code: 'SV', dialCode: '+503', name: 'El Salvador' },
  { code: 'NI', dialCode: '+505', name: 'Nicaragua' },
  { code: 'CR', dialCode: '+506', name: 'Costa Rica' },
  { code: 'PA', dialCode: '+507', name: 'Panamá' },
  { code: 'UY', dialCode: '+598', name: 'Uruguay' },
  { code: 'PR', dialCode: '+1787', name: 'Puerto Rico' },
  { code: 'BR', dialCode: '+55', name: 'Brasil' },
  { code: 'PT', dialCode: '+351', name: 'Portugal' },
  { code: 'FR', dialCode: '+33', name: 'Francia' },
  { code: 'DE', dialCode: '+49', name: 'Alemania' },
  { code: 'GB', dialCode: '+44', name: 'Reino Unido' },
  { code: 'IT', dialCode: '+39', name: 'Italia' },
]

function formatPhoneDisplay(digits: string): string {
  if (digits.length <= 3) return digits
  if (digits.length <= 6) return `${digits.slice(0, 3)} ${digits.slice(3)}`
  if (digits.length <= 10) return `${digits.slice(0, 3)} ${digits.slice(3, 6)} ${digits.slice(6)}`
  return `${digits.slice(0, 3)} ${digits.slice(3, 6)} ${digits.slice(6, 10)} ${digits.slice(10)}`
}

interface LeadForm {
  nombre: string
  apellido: string
  email: string
  terms: boolean
}

interface FormErrors {
  nombre?: string
  apellido?: string
  email?: string
  whatsapp?: string
  terms?: string
}

interface LeadCaptureModalProps {
  onComplete: () => void
}

export function LeadCaptureModal({ onComplete }: LeadCaptureModalProps) {
  const [form, setForm] = useState<LeadForm>({
    nombre: '',
    apellido: '',
    email: '',
    terms: false,
  })
  const [errors, setErrors] = useState<FormErrors>({})
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitted, setSubmitted] = useState(false)
  const [country, setCountry] = useState<Country>(COUNTRIES[0])
  const [phoneDigits, setPhoneDigits] = useState('')
  const [dropdownOpen, setDropdownOpen] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setDropdownOpen(false)
      }
    }
    if (dropdownOpen) {
      document.addEventListener('mousedown', handleClickOutside)
    }
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [dropdownOpen])

  const validate = (): boolean => {
    const newErrors: FormErrors = {}

    if (!form.nombre.trim() || form.nombre.trim().length < 2)
      newErrors.nombre = 'Ingresa tu nombre (mín. 2 caracteres)'

    if (!form.apellido.trim() || form.apellido.trim().length < 2)
      newErrors.apellido = 'Ingresa tu apellido (mín. 2 caracteres)'

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!form.email.trim() || !emailRegex.test(form.email))
      newErrors.email = 'Ingresa un email válido'

    if (!phoneDigits || phoneDigits.length < 7)
      newErrors.whatsapp = 'Ingresa un número de WhatsApp válido (mín. 7 dígitos)'

    if (!form.terms)
      newErrors.terms = 'Debes aceptar los términos para continuar'

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value, type, checked } = e.target
    setForm(prev => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
    // Limpiar error al escribir
    if (errors[name as keyof FormErrors]) {
      setErrors(prev => ({ ...prev, [name]: undefined }))
    }
  }

  const handlePhoneChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const digits = e.target.value.replace(/\D/g, '').slice(0, 14)
    setPhoneDigits(digits)
    if (errors.whatsapp) setErrors(prev => ({ ...prev, whatsapp: undefined }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!validate()) return

    setIsSubmitting(true)
    try {
      await fetch('/api/lead', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          nombre: form.nombre.trim(),
          apellido: form.apellido.trim(),
          email: form.email.trim().toLowerCase(),
          whatsapp: `${country.dialCode}${phoneDigits}`,
        }),
      })
    } catch {
      // Fallo silencioso — no bloqueamos al usuario si la red falla
    } finally {
      setIsSubmitting(false)
      setSubmitted(true)
      // Pequeña pausa para mostrar el mensaje de éxito
      setTimeout(() => onComplete(), 1400)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div className="absolute inset-0 bg-[#0D0D0D]/90 backdrop-blur-sm" />

      {/* Modal */}
      <div className="relative w-full max-w-md bg-[#1a1a1a] border border-[#41B3BF]/25 rounded-2xl shadow-2xl shadow-[#41B3BF]/10 overflow-hidden">
        {/* Top accent line */}
        <div className="h-0.5 w-full bg-gradient-to-r from-transparent via-[#41B3BF] to-transparent" />

        <div className="p-6 md:p-8">
          {submitted ? (
            /* ── Success state ── */
            <div className="flex flex-col items-center justify-center py-8 text-center gap-4">
              <div className="w-14 h-14 rounded-full bg-[#41B3BF]/15 border border-[#41B3BF]/40 flex items-center justify-center">
                <svg className="w-7 h-7 text-[#41B3BF]" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <h3 className="text-xl font-bold text-white">¡Todo listo!</h3>
              <p className="text-[#B6F2EC]/70 text-sm">Preparando tu experiencia…</p>
            </div>
          ) : (
            /* ── Form state ── */
            <>
              {/* Header */}
              <div className="mb-6 text-center">
                <div className="inline-flex items-center justify-center w-10 h-10 rounded-lg bg-gradient-to-br from-[#41B3BF] to-[#58A6A6] mb-4">
                  <svg className="w-5 h-5 text-[#0D0D0D]" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <h2 className="text-xl md:text-2xl font-bold text-white mb-1">
                    Diagnostico de Marca Personal
                </h2>
                <p className="text-[#B6F2EC]/60 text-sm">
                  Déjanos saber quién eres para personalizar tu experiencia.
                </p>
              </div>

              <form onSubmit={handleSubmit} noValidate className="space-y-4">
                {/* Nombre + Apellido */}
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <input
                      type="text"
                      name="nombre"
                      placeholder="Nombre *"
                      value={form.nombre}
                      onChange={handleChange}
                      maxLength={60}
                      className={`w-full bg-[#0D0D0D]/60 border rounded-lg px-3 py-2.5 text-sm text-white placeholder-white/30 outline-none transition-all duration-200 focus:ring-1 focus:ring-[#41B3BF]/60 ${
                        errors.nombre ? 'border-red-500/60' : 'border-white/10 focus:border-[#41B3BF]/50'
                      }`}
                    />
                    {errors.nombre && (
                      <p className="mt-1 text-xs text-red-400">{errors.nombre}</p>
                    )}
                  </div>
                  <div>
                    <input
                      type="text"
                      name="apellido"
                      placeholder="Apellido *"
                      value={form.apellido}
                      onChange={handleChange}
                      maxLength={60}
                      className={`w-full bg-[#0D0D0D]/60 border rounded-lg px-3 py-2.5 text-sm text-white placeholder-white/30 outline-none transition-all duration-200 focus:ring-1 focus:ring-[#41B3BF]/60 ${
                        errors.apellido ? 'border-red-500/60' : 'border-white/10 focus:border-[#41B3BF]/50'
                      }`}
                    />
                    {errors.apellido && (
                      <p className="mt-1 text-xs text-red-400">{errors.apellido}</p>
                    )}
                  </div>
                </div>

                {/* Email */}
                <div>
                  <input
                    type="email"
                    name="email"
                    placeholder="Email *"
                    value={form.email}
                    onChange={handleChange}
                    maxLength={100}
                    className={`w-full bg-[#0D0D0D]/60 border rounded-lg px-3 py-2.5 text-sm text-white placeholder-white/30 outline-none transition-all duration-200 focus:ring-1 focus:ring-[#41B3BF]/60 ${
                      errors.email ? 'border-red-500/60' : 'border-white/10 focus:border-[#41B3BF]/50'
                    }`}
                  />
                  {errors.email && (
                    <p className="mt-1 text-xs text-red-400">{errors.email}</p>
                  )}
                </div>

                {/* WhatsApp */}
                <div>
                  <div className="flex gap-2">
                    {/* Country code selector */}
                    <div ref={dropdownRef} className="relative flex-shrink-0">
                      <button
                        type="button"
                        onClick={() => setDropdownOpen(o => !o)}
                        className="flex items-center gap-1.5 h-full bg-[#0D0D0D]/60 border border-white/10 hover:border-[#41B3BF]/50 rounded-lg px-2.5 py-2.5 transition-all duration-200"
                      >
                        <FlagIcon code={country.code} className="w-5 h-auto rounded-sm" />
                        <span className="text-white/50 text-xs tabular-nums">{country.dialCode}</span>
                        <svg className={`w-3 h-3 text-white/30 transition-transform duration-200 ${dropdownOpen ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" strokeWidth="2.5" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
                        </svg>
                      </button>
                      {dropdownOpen && (
                        <div className="absolute top-full left-0 mt-1 z-50 bg-[#1a1a1a] border border-white/10 rounded-xl shadow-2xl w-56">
                          <div className="max-h-48 overflow-y-auto p-2">
                            <div className="grid grid-cols-5 gap-1">
                              {COUNTRIES.map((c) => (
                                <button
                                  key={c.code}
                                  type="button"
                                  title={`${c.name} (${c.dialCode})`}
                                  onClick={() => {
                                    setCountry(c)
                                    setDropdownOpen(false)
                                  }}
                                  className={`flex flex-col items-center justify-center p-1 rounded-lg transition-colors duration-150 hover:bg-[#41B3BF]/20 ${country.code === c.code ? 'bg-[#41B3BF]/25 ring-1 ring-[#41B3BF]/40' : ''}`}
                                >
                                  <FlagIcon code={c.code} className="w-6 h-auto rounded-sm" />
                                  <span className="text-[9px] text-white/30 mt-0.5 tabular-nums">{c.dialCode}</span>
                                </button>
                              ))}
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                    {/* Phone number input */}
                    <input
                      type="tel"
                      inputMode="numeric"
                      placeholder="Número de WhatsApp *"
                      value={formatPhoneDisplay(phoneDigits)}
                      onChange={handlePhoneChange}
                      className={`flex-1 min-w-0 bg-[#0D0D0D]/60 border rounded-lg px-3 py-2.5 text-sm text-white placeholder-white/30 outline-none transition-all duration-200 focus:ring-1 focus:ring-[#41B3BF]/60 ${
                        errors.whatsapp ? 'border-red-500/60' : 'border-white/10 focus:border-[#41B3BF]/50'
                      }`}
                    />
                  </div>
                  {errors.whatsapp && (
                    <p className="mt-1 text-xs text-red-400">{errors.whatsapp}</p>
                  )}
                </div>

                {/* Terms */}
                <div>
                  <label className="flex items-start gap-3 cursor-pointer group">
                    <div className="relative flex-shrink-0 mt-0.5">
                      <input
                        type="checkbox"
                        name="terms"
                        checked={form.terms}
                        onChange={handleChange}
                        className="sr-only"
                      />
                      <div className={`w-4 h-4 rounded border transition-all duration-200 flex items-center justify-center ${
                        form.terms
                          ? 'bg-[#41B3BF] border-[#41B3BF]'
                          : errors.terms
                          ? 'border-red-500/60 bg-transparent'
                          : 'border-white/20 bg-transparent group-hover:border-[#41B3BF]/50'
                      }`}>
                        {form.terms && (
                          <svg className="w-2.5 h-2.5 text-[#0D0D0D]" fill="none" stroke="currentColor" strokeWidth="3" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                          </svg>
                        )}
                      </div>
                    </div>
                    <span className="text-xs text-[#B6F2EC]/60 leading-relaxed">
                      Acepto los{' '}
                      <a
                        href="https://datagen.mx/terminos-y-condiciones/"
                        target="_blank"
                        rel="noopener noreferrer"
                        onClick={e => e.stopPropagation()}
                        className="text-[#41B3BF] hover:underline"
                      >
                        Términos y Condiciones
                      </a>{' '}
                      y la{' '}
                      <a
                        href="https://datagen.mx/politica-de-privacidad/"
                        target="_blank"
                        rel="noopener noreferrer"
                        onClick={e => e.stopPropagation()}
                        className="text-[#41B3BF] hover:underline"
                      >
                        Política de Privacidad
                      </a>
                    </span>
                  </label>
                  {errors.terms && (
                    <p className="mt-1 text-xs text-red-400 pl-7">{errors.terms}</p>
                  )}
                </div>

                {/* Submit */}
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="w-full mt-2 bg-gradient-to-r from-[#41B3BF] to-[#58A6A6] hover:from-[#58A6A6] hover:to-[#41B3BF] disabled:opacity-60 disabled:cursor-not-allowed text-[#0D0D0D] font-bold py-3 px-6 rounded-lg transition-all duration-300 transform hover:scale-[1.02] active:scale-[0.98] shadow-lg hover:shadow-[#41B3BF]/30 text-sm"
                >
                  {isSubmitting ? (
                    <span className="flex items-center justify-center gap-2">
                      <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
                      </svg>
                      Enviando…
                    </span>
                  ) : (
                    '¡Comenzar mi diagnóstico!'
                  )}
                </button>
              </form>
            </>
          )}
        </div>

        {/* Bottom accent line */}
        <div className="h-0.5 w-full bg-gradient-to-r from-transparent via-[#41B3BF]/40 to-transparent" />
      </div>
    </div>
  )
}
