# Esssentiardo AI - Servidor Completo

Este proyecto ahora tiene dos servidores que trabajan juntos:

## 🌟 Servidor 1: Landing Page (Puerto 5000)

Sirve el selector de perfil estilo Netflix como página de inicio.

**Iniciar:**

```bash
python landing_server.py
```

**URL:** `http://localhost:5000`

## 🤖 Servidor 2: Chainlit Chat (Puerto 8003)

Maneja el chat con OpenAI Assistant.

**Iniciar:**

```bash
python -m chainlit run app_chainlit.py -w --port 8003
```

**URL:** `http://localhost:8003`

---

## 🚀 Cómo Usar

### Desarrollo Local

1. **Terminal 1 - Inicia Chainlit:**

   ```bash
   python -m chainlit run app_chainlit.py -w --port 8003
   ```

2. **Terminal 2 - Inicia Landing Server:**

   ```bash
   python landing_server.py
   ```

3. **Abre tu navegador:**

   ```
   http://localhost:5000
   ```

4. **Flujo:**
   - Ves el selector Netflix
   - Seleccionas "Háblame al Chile" o "Háblame Bonito"
   - Eres redirigido a Chainlit con el perfil seleccionado
   - ¡Empiezas a chatear!

---

## 🌐 Deployment en Producción

Cuando despliegues en tu dominio, actualiza:

### En `public/select-profile.html` (línea 237):

```javascript
// Cambiar de:
window.location.href = "http://localhost:8003/?chat_profile=" + profileName;

// A tu dominio:
window.location.href =
  "https://tudominio.com/chat/?chat_profile=" + profileName;
```

### En `landing_server.py` (línea 28):

```python
# Cambiar de:
return redirect('http://localhost:8003')

# A tu dominio:
return redirect('https://tudominio.com/chat')
```

---

## 📦 Deployment Sugerido

### Opción 1: Servidor Único con Nginx

- Nginx sirve `select-profile.html` en `/`
- Proxy pass a Chainlit en `/chat`

### Opción 2: Dos Servicios Separados

- Landing page en `tudominio.com`
- Chainlit en `chat.tudominio.com` o `tudominio.com/chat`

### Opción 3: Vercel + Railway

- Landing page (HTML estático) en Vercel
- Chainlit en Railway o Render

---

## 🔧 Variables de Entorno

Asegúrate de configurar en `.env`:

```env
OPENAI_API_KEY=sk-proj-...
ASSISTANT_ID=asst_...
MAKE_WEBHOOK_URL=https://hook.us1.make.com/...
```

---

## ✅ Checklist de Deployment

- [ ] Actualizar URLs en `select-profile.html`
- [ ] Actualizar redirect en `landing_server.py`
- [ ] Configurar variables de entorno en producción
- [ ] Configurar HTTPS/SSL
- [ ] Configurar CORS si es necesario
- [ ] Probar flujo completo en producción

---

**¡Tu aplicación está lista para deployment!** 🚀
