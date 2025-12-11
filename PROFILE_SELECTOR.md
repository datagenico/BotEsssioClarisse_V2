# Esssentiardo AI - Selector de Perfil

Para usar la aplicación con el selector de perfil estilo Netflix:

## Opción 1: Página HTML Standalone (Recomendado para UI tipo Netflix)

1. Abre el archivo `public/select-profile.html` en tu navegador:

   ```
   file:///c:/Proyectos/webhook_mcp/public/select-profile.html
   ```

2. Asegúrate de que Chainlit esté corriendo:

   ```bash
   chainlit run app_chainlit.py -w
   ```

3. Selecciona tu perfil en la página HTML
4. Serás redirigido automáticamente a Chainlit con el perfil seleccionado

## Opción 2: Chainlit Directo (Selector nativo)

1. Ejecuta Chainlit:

   ```bash
   chainlit run app_chainlit.py -w
   ```

2. Abre `http://localhost:8000`
3. Chainlit mostrará su selector de perfiles nativo

## Perfiles Disponibles

- **Háblame al Chile** (Esssio): Respuestas directas y rápidas
- **Háblame Bonito** (Clarissse): Respuestas empáticas y detalladas

## Notas

- La página HTML (`select-profile.html`) ofrece la experiencia más cercana a Netflix
- Los iconos son SVG personalizados sin emojis
- El Thread ID está oculto en los mensajes de bienvenida
