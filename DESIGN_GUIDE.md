# Guía del Nuevo Diseño

## Para Acceder a la Aplicación

### 1. Abre tu navegador en:
```
http://localhost:3000
```

### 2. Verás la página de inicio elegante

```
         Webhook MCP
    
    Elige tu Asistente
    
[Card Esssio]    [Card Clarissse]
```

Ambas cards tienen:
- Icono elegante (sin emoji)
- Nombre del agente
- Subtítulo profesional
- 3 características con checkmark
- Botón "Conectar" en cyan

### 3. Haz click en "Conectar con Esssio" o "Conectar con Clarissse"

El botón es totalmente clickeable. Serás redirigido a la interfaz de chat.

### 4. En la interfaz de Chat

```
← [Nombre del Agente]          [● Conectado]
─────────────────────────────────────────

Mensajes de la conversación
(El agente en cyan, tú en gris)

─────────────────────────────────────────
[Escribe tu mensaje aquí...]    [→]
Enter para enviar · Shift+Enter para nueva línea
```

---

## Qué Verás Nuevo

### En la Landing

✨ **Colores elegantes**:
- Fondo: Negro profundo (#0D0D0D)
- Cards: Gris oscuro (#323232)
- Acentos: Cyan sofisticado (#41B3BF)
- Texto: Blanco y cyan claro (#B6F2EC)

🎯 **Iconos profesionales**:
- Reloj para Esssio (velocidad)
- Engranaje para Clarissse (precisión)
- Checkmarks para características
- Sin emojis coloridos

🔮 **Efectos sutiles**:
- Hover: Borde cyan brillante
- Iconos se agrandan suavemente
- Shadow sutil en cards
- Transiciones smooth

### En el Chat

💬 **Mensajes diferenciados**:
- Tus mensajes: Gris oscuro
- Mensajes del agente: Cyan claro
- Cada uno con timestamp

⌚ **Indicadores elegantes**:
- Status: Punto animado + texto
- Escribiendo: Tres puntos con bounce
- Errores: Icono + texto en rojo suave

⌨️ **Input profesional**:
- Fondo gris oscuro
- Borde subtle
- Focus: Brilla en cyan
- Botón enviar: Gradiente cyan

---

## Paleta de Colores Explicada

### Negro Profundo (#0D0D0D)
- **Uso**: Fondo principal
- **Razón**: Base oscura elegante que no cansa la vista

### Gris Oscuro (#323232)
- **Uso**: Backgrounds de componentes
- **Razón**: Contrasta con negro sin ser claro

### Cyan Elegante (#41B3BF)
- **Uso**: Bordes, iconos, acentos
- **Razón**: Color primario profesional, sofisticado

### Teal Suave (#58A6A6)
- **Uso**: Gradientes, transiciones
- **Razón**: Complementa cyan, más suave

### Cyan Claro (#B6F2EC)
- **Uso**: Texto secundario, acentos fuertes
- **Razón**: Alto contraste, legibilidad

**Filosofía**: Colores oscuros elegantes con acentos cyan. No hay colores llamativos (rojo, naranja, amarillo). Todo es sofisticado.

---

## Funciones Clave

### Botones

| Botón | Acción | Destino |
|-------|--------|---------|
| Conectar Esssio | Click | Chat con Esssio |
| Conectar Clarissse | Click | Chat con Clarissse |
| ← (En chat) | Click | Regresa a landing |
| → (Enviar) | Click/Enter | Envía mensaje |

**Importante**: Los botones ahora están 100% funcionales. No hay ningún click que no funcione.

### Navegación

**Landing → Chat**:
1. Click en "Conectar con [Nombre]"
2. Se abre la URL: `/chat?agent=Esssio` o `?agent=Clarissse`
3. Backend selecciona el agente
4. Frontend inicializa la conversación

**Chat → Landing**:
1. Click en ← en la esquina superior izquierda
2. Regresa a http://localhost:3000
3. Puedes seleccionar otro agente

---

## Responsividad

El diseño funciona perfectamente en:

```
Desktop (1920px)    ✓ Optimal
Laptop (1366px)     ✓ Optimal
Tablet (768px)      ✓ Grid se adapta a 1 columna
Mobile (375px)      ✓ Completamente responsive
```

Intenta redimensionar tu navegador y verás cómo se adapta elegantemente.

---

## Troubleshooting

### "El botón no responde"
✅ **Solucionado**: Los botones ahora usan `onClick` con `router.push()`.

### "Veo colores diferentes"
✅ **Es normal**: Tu navegador puede renderizar colores ligeramente diferente.
Pero la paleta es: `#0D0D0D`, `#323232`, `#41B3BF`, `#58A6A6`, `#B6F2EC`.

### "El chat no se conecta"
- Verifica que el backend esté en http://localhost:8000
- Abre las DevTools (F12) → Console para ver errores
- Intenta recargar la página

### "La página se ve pixelada"
- Asegúrate de estar en 100% zoom
- Intenta con Ctrl+0 para resetear zoom

---

## Próximas Mejoras Sugeridas

Si quieres ajustar el diseño en el futuro:

### Cambiar colores
1. Abre `tailwind.config.js`
2. Modifica los valores en `colors.brand`
3. Actualiza los hex codes en `.tsx` files

### Cambiar iconos
1. Abre `page.tsx` o `chat/page.tsx`
2. Busca `<svg>`
3. Reemplaza el path con nuevo icono

### Agregar animaciones
1. Abre `globals.css`
2. Añade nuevas `@keyframes`
3. Úsalas en las clases

### Cambiar tipografía
1. Modifica el `font-family` en `globals.css`
2. Ajusta los `font-size` en Tailwind

---

## Datos Técnicos

### Frontend
- **Framework**: Next.js 15.5.8
- **Styling**: Tailwind CSS 3.x
- **Lenguaje**: TypeScript + React
- **Puerto**: 3000

### Backend
- **Framework**: FastAPI
- **Servidor**: Uvicorn
- **Lenguaje**: Python 3.13
- **Puerto**: 8000

### API Endpoints
- `GET /api/health` - Health check
- `POST /api/select-agent` - Seleccionar agente
- `POST /api/chat` - Enviar mensaje

---

## Conclusión

El nuevo diseño es:
- ✨ Profesional y elegante
- 🎯 Completamente funcional
- 📱 Responsive en todos los dispositivos
- ⚡ Moderno y actual
- 🔧 Fácil de personalizar

**¡Disfruta de tu nueva interfaz!**

---

Preguntas frecuentes: Ver [DESIGN_CHANGELOG.md](DESIGN_CHANGELOG.md)  
Detalles técnicos: Ver [DESIGN_SUMMARY.md](DESIGN_SUMMARY.md)
