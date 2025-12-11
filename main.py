from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from chainlit.utils import mount_chainlit
import os

app = FastAPI()

# Mount the static directory for CSS/JS/Images
# We mount it at /public so it matches the existing references in HTML
app.mount("/public", StaticFiles(directory="public"), name="public")

@app.get("/")
async def read_root():
    # Serve the profile selection page as the landing page
    return FileResponse("public/select-profile.html")

# Mount the Chainlit app at /chat
# Note: target is the filename of your chainlit app without .py
mount_chainlit(app=app, target="app_chainlit.py", path="/chat")

from fastapi.responses import RedirectResponse
import time

@app.get("/switch-profile/{profile_name}")
async def switch_profile(profile_name: str):
    """
    Endpoint intermedio para limpiar cookies y redirigir.
    Esto garantiza que Chainlit olvide la sesión anterior.
    """
    # Timestamp para romper caché
    ts = int(time.time())
    
    # Redirigir al chat con el perfil seleccionado
    response = RedirectResponse(url=f"/chat?profile={profile_name}&t={ts}")
    
    # Destruir la cookie de sesión de Chainlit
    response.delete_cookie(key="chainlit-session", path="/chat")
    response.delete_cookie(key="chainlit-session", path="/")
    
    return response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
