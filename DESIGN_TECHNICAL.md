# Especificaciones Técnicas - Rediseño

## Archivos Modificados

### 1. `frontend/src/app/page.tsx` (164 líneas)

**Cambios principales**:
- Removido componente `<Link>` envolvente
- Implementado `onClick` directo con `router.push()`
- Actualizada toda la paleta de colores
- Reemplazados todos los emojis con iconos SVG

**Colores usados**:
```typescript
bg-gradient-to-br from-[#0D0D0D] via-[#1a1a1a] to-[#0D0D0D]  // Fondo
bg-[#323232]    // Cards
border-[#41B3BF]/20 → border-[#41B3BF]/50  // Bordes (hover)
text-[#41B3BF]  // Texto primario
text-[#B6F2EC]  // Texto secundario
from-[#41B3BF] to-[#58A6A6]  // Gradiente botones
```

**Iconos SVG**:
- Logo: Lightning (⚡) - `M13 10V3L4 14h7v7l9-11h-7z`
- Esssio: Clock - `M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12a9 9 0 11-18 0...`
- Clarissse: Settings - `M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4...`
- Features: Checkmark - `M5 13l4 4L19 7`

**Propiedades SVG**:
- `strokeWidth="1.5"` o `strokeWidth="2"` (elegancia)
- `fill="none"` en todos (stroke style)
- `viewBox="0 0 24 24"` (estándar)

---

### 2. `frontend/src/app/chat/page.tsx` (294 líneas)

**Cambios principales**:
- Botón atrás con `onClick` → `router.push('/')`
- Actualizada toda la paleta de colores
- Status badge con dot animado
- Reemplazados emojis en subtítulos

**Colores por sección**:

```typescript
// Header
bg-[#0D0D0D]/80 backdrop-blur-sm
border-b border-[#323232]

// Status Badge
Conectando: bg-[#323232]/50 border-[#58A6A6]/30 text-[#B6F2EC]
Conectado: bg-[#41B3BF]/10 border-[#41B3BF]/30 text-[#41B3BF]
Desconectado: bg-red-500/10 border-red-500/30 text-red-300

// Spinner
border-2 border-[#323232] border-t-[#41B3BF] border-r-[#41B3BF]

// Mensajes
Usuario: bg-[#323232] text-white border-[#41B3BF]/20
Agente: bg-[#41B3BF]/10 border-[#41B3BF]/30 text-[#B6F2EC]

// Input
bg-[#323232] border-[#41B3BF]/20
focus:border-[#41B3BF]/50 focus:ring-[#41B3BF]/30

// Botón
from-[#41B3BF] to-[#58A6A6] text-[#0D0D0D]
```

**Animaciones**:
- Loading dots: `animate-bounce` con delay (0ms, 150ms, 300ms)
- Status dot: `animate-pulse`
- Messages: `animate-in fade-in slide-in-from-bottom-2 duration-300`

---

### 3. `frontend/tailwind.config.js`

**Cambios**:
```javascript
colors: {
  brand: {
    black: '#0D0D0D',      // PRIMARY - Fondo
    dark: '#323232',       // SECONDARY - Backgrounds
    primary: '#41B3BF',    // ACCENT - Primario
    secondary: '#58A6A6',  // ACCENT - Secundario
    accent: '#B6F2EC',     // TEXT - Acentos
  }
}
```

**Nota**: Los colores se usan directamente como hex en className (ej: `bg-[#323232]`) para control preciso.

---

### 4. `frontend/src/app/globals.css`

**Scrollbar**:
```css
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, #41B3BF 0%, #58A6A6 100%);
  border-radius: 4px;
}

/* Firefox */
* {
  scrollbar-color: #41B3BF #0D0D0D;
}
```

**Animaciones nuevas**:
```css
@keyframes glow {
  0%, 100% { box-shadow: 0 0 20px rgba(65, 179, 191, 0.1); }
  50% { box-shadow: 0 0 30px rgba(65, 179, 191, 0.2); }
}

@keyframes slideInFromTop {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}
```

**Background**:
```css
background: linear-gradient(to bottom right, #0D0D0D, #1a1a1a, #0D0D0D);
```

---

## Estructura de Componentes

### Landing Page (`page.tsx`)

```
<main> (gradient bg)
  ├─ Header
  │  ├─ Logo Icon + Title
  │  └─ Subtitle
  │
  ├─ Cards Grid (md:grid-cols-2)
  │  ├─ Card Esssio
  │  │  ├─ Icon Badge
  │  │  ├─ Title + Subtitle
  │  │  ├─ Description
  │  │  ├─ Features (3x)
  │  │  └─ Button
  │  │
  │  └─ Card Clarissse
  │     └─ (Misma estructura)
  │
  └─ Footer
```

### Chat Page (`chat/page.tsx`)

```
<div> (gradient bg)
  ├─ Header (sticky)
  │  ├─ Back Button
  │  ├─ Agent Name + Subtitle
  │  └─ Status Badge
  │
  ├─ Messages Area (scrollable)
  │  ├─ Loading State (spinner)
  │  └─ Messages Loop
  │     ├─ User Messages
  │     ├─ Agent Messages
  │     └─ Loading Indicator
  │
  ├─ Error Display (conditional)
  │  └─ Error Message con Icon
  │
  └─ Input Area (sticky)
     ├─ Text Input
     ├─ Send Button
     └─ Help Text
```

---

## Sistema de Colores

### Matriz de Aplicación

| Componente | Color | Hex | Uso |
|-----------|-------|-----|-----|
| Fondo principal | Negro | #0D0D0D | base |
| Backgrounds | Gris | #323232 | cards, input |
| Bordes activos | Cyan | #41B3BF | focus, hover |
| Bordes sutiles | Cyan 20% | #41B3BF/20 | default state |
| Texto acento | Cyan claro | #B6F2EC | secundario |
| Gradientes | Cyan→Teal | #41B3BF→#58A6A6 | botones |
| Mensajes | Gris | #323232 | usuario |
| Mensajes | Cyan 10% | #41B3BF/10 | agente |

---

## Transiciones y Animaciones

### Duración Estándar
```
Fast:    duration-200  (botones)
Medium:  duration-300  (transiciones)
Slow:    duration-500  (hovers)
```

### Easing
```
ease-out   (entrada)
ease-in    (salida)
linear     (spin)
```

### Specific Animations

| Elemento | Animación | Duración |
|----------|-----------|----------|
| Mensajes | slideInFromBottom | 300ms |
| Botones | scale (105%→95%) | 200ms |
| Icons | scale (110%) | 300ms |
| Loading dots | bounce | indefinida |
| Spinner | spin | 2s+ |
| Glows | pulse/glow | 2s |

---

## Media Queries

### Breakpoints Tailwind
```
sm: 640px
md: 768px
lg: 1024px
xl: 1280px
2xl: 1536px
```

### Responsive Design
```
<480px:  1 column (mobile)
480-768: 1-2 columns
768px+:  2 columns (tablet+)
1280px+: Full width optimized
```

**Aplicado**:
```tsx
className="grid md:grid-cols-2 gap-8"  // 1 col mobile, 2 col desktop
className="max-w-5xl"  // Ancho máximo
className="text-6xl md:text-7xl"  // Tamaños responsivos
```

---

## Performance Optimizaciones

### Code Splitting
- Next.js automático por ruta (`/` y `/chat`)
- Lazy loading de componentes

### Asset Optimization
- SVG inline (sin requests extra)
- Sin imágenes (apenas CSS)
- Gradientes en CSS (no imágenes)

### Rendering
- `'use client'` en ambos archivos
- React hooks optimizados
- No re-renders innecesarios

### Bundle Size
- Tailwind CSS: ~30KB (minified)
- React + Next.js: Auto-optimizado

---

## Validación y Seguridad

### Frontend
- Validación de agent name: `validateAgent()`
- Sanitización de mensajes: `sanitizeMessage()`
- Validación de session ID: `validateSessionId()`

### Colores Seguros
- Alto contraste (WCAG AA)
- No depende de color solo
- Indicadores adicionales (dot, texto)

---

## Browser Support

| Feature | Chrome | Firefox | Safari | Edge |
|---------|--------|---------|--------|------|
| Gradient | ✅ | ✅ | ✅ | ✅ |
| CSS Scroll | ✅ | ✅ | ⚠️ | ✅ |
| Backdrop-blur | ✅ | ✅ | ✅ | ✅ |
| SVG Stroke | ✅ | ✅ | ✅ | ✅ |
| CSS Animation | ✅ | ✅ | ✅ | ✅ |

**Nota**: Safari requiere `-webkit-` para algunos scrollbar styles (ya incluido).

---

## Cómo Modificar Colores Futuros

### Opción 1: Usar Tailwind Config
```javascript
// tailwind.config.js
colors: {
  brand: {
    black: '#NUEVO_COLOR',
    dark: '#NUEVO_COLOR',
    primary: '#NUEVO_COLOR',
    secondary: '#NUEVO_COLOR',
    accent: '#NUEVO_COLOR',
  }
}
```

Luego usar: `bg-brand-primary`, `text-brand-accent`

### Opción 2: Colores Inline (Actual)
```tsx
// Reemplazar en archivos
from-[#41B3BF] → from-[#NUEVO_COLOR]
text-[#B6F2EC] → text-[#NUEVO_COLOR]
```

### Opción 3: CSS Variables
```css
:root {
  --color-primary: #41B3BF;
  --color-secondary: #58A6A6;
}
```

Luego usar: `bg-[color:var(--color-primary)]`

---

## Testing Checklist

- ✅ Landing: Ambos botones clickeables
- ✅ Chat: Conexión correcta
- ✅ Mensajes: Aparecen en tiempo real
- ✅ Responsivo: Funciona en móvil
- ✅ Scrollbar: Gradiente visible
- ✅ Animaciones: Smooth sin lag
- ✅ Colores: Correctos en todos los elementos
- ✅ Iconos: Visibles y escalables
- ✅ Accesibilidad: Contraste suficiente

---

**Especificaciones completadas y documentadas.**  
Toda la implementación sigue estándares de diseño moderno y mejores prácticas web.
