import { NextRequest, NextResponse } from 'next/server'

const WEBHOOK_URL = process.env.LEAD_WEBHOOK_URL

export async function POST(req: NextRequest) {
  if (!WEBHOOK_URL) {
    return NextResponse.json({ error: 'Webhook not configured' }, { status: 503 })
  }

  let body: unknown
  try {
    body = await req.json()
  } catch {
    return NextResponse.json({ error: 'Invalid JSON' }, { status: 400 })
  }

  // Validación básica server-side
  const { nombre, apellido, email, whatsapp } = body as Record<string, string>
  if (!nombre || !apellido || !email || !whatsapp) {
    return NextResponse.json({ error: 'Missing required fields' }, { status: 400 })
  }

  try {
    const upstream = await fetch(WEBHOOK_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        nombre: String(nombre).trim().slice(0, 100),
        apellido: String(apellido).trim().slice(0, 100),
        email: String(email).trim().toLowerCase().slice(0, 200),
        whatsapp: String(whatsapp).trim().slice(0, 30),
        source: 'EsssentIA - Portal Landing',
        timestamp: new Date().toISOString(),
      }),
    })

    if (!upstream.ok) {
      return NextResponse.json({ error: 'Upstream error' }, { status: 502 })
    }

    return NextResponse.json({ ok: true })
  } catch {
    return NextResponse.json({ error: 'Failed to forward lead' }, { status: 502 })
  }
}
