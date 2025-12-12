# Quick Reference - Customización del Diseño

## Cambiar la Paleta de Colores

Si quieres usar otros colores en el futuro, estos son los archivos y líneas clave:

### 1. Landing Page (`src/app/page.tsx`)

**Principales colores usados**:

```tsx
// Línea 17: Fondo principal
className="min-h-screen bg-gradient-to-br from-[#0D0D0D] via-[#1a1a1a] to-[#0D0D0D]"

// Línea 23: Logo background
className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#41B3BF] to-[#58A6A6]"

// Línea 38: Titulo
className="text-6xl md:text-7xl font-bold text-white"

// Línea 41: Subtítulo
className="text-lg text-[#B6F2EC]"

// Línea 57: Cards background
className="relative bg-[#323232] border border-[#41B3BF]/20"

// Línea 77: Botones
className="w-full bg-gradient-to-r from-[#41B3BF] to-[#58A6A6]"
```

**Para cambiar todo rápido**, busca y reemplaza:
- `#0D0D0D` → tu nuevo negro
- `#323232` → tu nuevo gris
- `#41B3BF` → tu nuevo cyan
- `#58A6A6` → tu nuevo teal
- `#B6F2EC` → tu nuevo cyan claro

### 2. Chat Interface (`src/app/chat/page.tsx`)

**Ubicaciones de color**:
- Línea 108: Header background
- Línea 115: Status badge colors
- Línea 160: Spinner border colors
- Línea 185: User message background
- Línea 188: Agent message background
- Línea 225: Input field styling

**Cambios rápidos**:
Ctrl+H (Find & Replace) y reemplaza los hex codes.

### 3. Globals.css

**Scrollbar**:
```css
/* Línea 35 */
background: linear-gradient(180deg, #41B3BF 0%, #58A6A6 100%);
```

**Background principal**:
```css
/* Línea 20 */
background: linear-gradient(to bottom right, #0D0D0D, #1a1a1a, #0D0D0D);
```

---

## Cambiar Iconos

### Cambiar Icono de Esssio (página inicial)

**Ubicación**: `src/app/page.tsx` línea ~64

**Actual** (Clock):
```tsx
<svg className="w-8 h-8 text-[#41B3BF]" fill="none" stroke="currentColor" strokeWidth="1.5" viewBox="0 0 24 24">
  <path strokeLinecap="round" strokeLinejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707..." />
</svg>
```

**Para cambiar**:
1. Abre [heroicons.com](https://heroicons.com) o [tabler-icons.io](https://tabler-icons.io)
2. Copia el path SVG del icono que quieras
3. Reemplaza el `<path d="..."/>` 
4. Mantén el `strokeWidth` y `viewBox`

**Ejemplos de iconos alternativos**:
- Spark: `M9.813 15.904L9 18.75l-.905-2.846m10.712-6.906l2.846.906-2.846.905m6.522 6.522l-2.846.906.906 2.846 2.846-.906m-8.268-12.84a7.5 7.5 0 110 15 7.5 7.5 0 010-15z`
- Zap: `M13 10V3L4 14h7v7l9-11h-7z`
- Flame: `M17.657 18.243L17.969 6.57c.088-.58-.22-1.125-.644-1.229l-2.477-.592a.5.5 0 00-.496.767L15.327 9H8.5...`

### Cambiar Icono de Clarissse (página inicial)

**Ubicación**: `src/app/page.tsx` línea ~88

**Actual** (Settings/Gear):
```tsx
<path strokeLinecap="round" strokeLinejoin="round" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
```

**Alternativas elegantes**:
- Compass: `M16.88 3.553L7.12 2.221a1 1 0 00-1.08 1.068l1.338 9.76a1 1 0 00.747.812l9.76 1.332a1 1 0 001.068-1.08L17.692 3.553a1 1 0 00-.813-.747z`
- Brain: `M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12a9 9 0 11-18 0 9 9 0 0118 0m-.707 4.293l.707.707M9 12a3 3 0 106 0 3 3 0 00-6 0z`
- Lightbulb: `M12 18v-5.43a9.002 9.002 0 015.753-8.39M12 18c-3.728 0-6.75 1.122-6.75 2.5s3.022 2.5 6.75 2.5 6.75-1.122 6.75-2.5c0-1.178-2.175-2.207-5.146-2.389`

---

## Cambiar Textos y Descripciones

### Landing - Títulos

**Línea 38**: "Elige tu Asistente"  
→ Cambiar a: "Selecciona tu IA" o lo que prefieras

**Línea 41**: "Conecta con inteligencias distintas..."  
→ Tu subtítulo personalizado

### Agent Names

**Línea 66**: `<h2 className="text-4xl font-bold text-white mb-2">Esssio</h2>`  
**Línea 90**: `<h2 className="text-4xl font-bold text-white mb-2">Clarissse</h2>`

Cambia los nombres directamente aquí.

### Agent Descriptions

**Línea 76**: Descripción de Esssio  
**Línea 100**: Descripción de Clarissse

Reemplaza con tu texto.

### Button Text

**Línea 112**: `<button className="...">Conectar con Esssio</button>`  
**Línea 136**: `<button className="...">Conectar con Clarissse</button>`

---

## Cambiar Animaciones

### Global Duration

En `globals.css`, las animaciones base:

```css
@keyframes slideInFromBottom {
  from { transform: translateY(10px); }  /* ← Cambia 10px */
  to { transform: translateY(0); }
}

.animate-in {
  animation: slideInFromBottom 0.3s ease-out;  /* ← Cambia 0.3s */
}
```

**Cambios comunes**:
- Más rápido: `0.3s` → `0.15s`
- Más lento: `0.3s` → `0.5s`
- Mayor movimiento: `10px` → `20px`

### Button Hover Effect

En `page.tsx` línea ~110:

```tsx
className="... transition-all duration-300 transform group-hover:scale-105"
```

Cambios:
- `duration-300` → velocidad (más rápido/lento)
- `scale-105` → `scale-110` (más zoom)

---

## Agregar Efectos Nuevos

### Agregar Brillo en Cards

En `globals.css`:
```css
.glow-card {
  animation: glow 2s ease-in-out infinite;
}

@keyframes glow {
  0%, 100% { box-shadow: 0 0 20px rgba(65, 179, 191, 0.1); }
  50% { box-shadow: 0 0 30px rgba(65, 179, 191, 0.3); }
}
```

Luego en `page.tsx`:
```tsx
<div className="relative bg-[#323232] ... glow-card">
```

### Agregar Efecto en Iconos

```tsx
<svg className="... animate-spin-slow">
  {/* contenido */}
</svg>
```

O en `tailwind.config.js`:
```javascript
animation: {
  'icon-pulse': 'pulse 3s ease-in-out infinite',
}
```

---

## Estructura de Carpetas para Referencia

```
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx          ← Landing (colores, iconos, textos)
│   │   ├── chat/
│   │   │   └── page.tsx      ← Chat (colores)
│   │   ├── globals.css       ← Animaciones, scrollbar
│   │   └── layout.tsx        ← Metadata
│   ├── components/           ← Componentes (opcional)
│   └── lib/
│       └── api.ts            ← Llamadas API
├── tailwind.config.js        ← Config de colores/animaciones
├── package.json
└── tsconfig.json
```

---

## Testing después de cambios

**Después de modificar algo**:

1. Guarda el archivo (Ctrl+S)
2. El navegador debería actualizar automáticamente
3. Si no, presiona Ctrl+Shift+R (reload sin cache)
4. Abre DevTools (F12) para ver errores

**Errores comunes**:
- Sintaxis incorrecto en className → Error de compilación
- Hex color mal formateado → Color no aplica
- Animación mal nombrada → No hace nada

---

## Recursos Útiles

- **Colores**: [TailwindCSS Color Generator](https://tailwindcolor.com/)
- **Iconos**: [Heroicons](https://heroicons.com/) o [Tabler Icons](https://tabler-icons.io/)
- **Gradientes**: [Gradient Generator](https://cssgradient.io/)
- **Animaciones**: [Animate.css](https://animate.style/)

---

## Preguntas Frecuentes

**P: ¿Cómo cambio el color de todo rápido?**  
R: Usa Find & Replace (Ctrl+H) y reemplaza los hex codes.

**P: ¿Los cambios se ven en tiempo real?**  
R: Sí, Next.js tiene Hot Module Replacement (HMR).

**P: ¿Qué pasa si cometo un error?**  
R: Next.js muestra un error en pantalla roja, corrígelo y listo.

**P: ¿Puedo usar Tailwind directamente?**  
R: Sí, pero los colores custom están en hex para precisión.

**P: ¿Cómo agrego fuentes nuevas?**  
R: En `tailwind.config.js` bajo `theme.extend.fontFamily`.

---

**Guía de Customización completada.**  
¡Todo listo para personalizar! 🎨
