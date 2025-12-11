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

# Mount the Dual-App Architecture
# 1. Esssio App
mount_chainlit(app=app, target="app_esssio.py", path="/esssio")

# 2. Clarissse App
mount_chainlit(app=app, target="app_clarissse.py", path="/clarissse")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
