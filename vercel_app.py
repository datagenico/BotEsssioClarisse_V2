import os
import shutil
import sys

# --- VERCEL CONFIGURATION (MUST BE FIRST) ---
# Esta lógica debe ejecutarse ANTES de importar chainlit
if os.environ.get("VERCEL"):
    print("🚀 Detected Vercel environment. Setting up /tmp workspace...")
    
    # Directorio actual (donde Vercel coloca los archivos, solo lectura)
    ROOT_DIR = os.getcwd()
    # Directorio de trabajo temporal (escritura permitida)
    TMP_DIR = "/tmp/chainlit_app"
    
    # Limpiamos el directorio temporal si ya existe para evitar conflictos
    if os.path.exists(TMP_DIR):
        shutil.rmtree(TMP_DIR)
    os.makedirs(TMP_DIR)
    
    # Lista de archivos y carpetas que tu app necesita
    # Ajusta esta lista si tienes otros archivos importantes
    files_to_copy = [
        ".chainlit",       # Configuración de Chainlit
        "public",          # Iconos y assets
        "app_chainlit.py", # Tu código principal
        ".env",            # Variables de entorno
        "chainlit.md"      # Si tienes un readme de chainlit
    ]
    
    for item in files_to_copy:
        src = os.path.join(ROOT_DIR, item)
        dst = os.path.join(TMP_DIR, item)
        if os.path.exists(src):
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
            print(f"✅ Copied {item} to {dst}")
    
    # Cambiamos el directorio de trabajo a /tmp
    os.chdir(TMP_DIR)
    sys.path.insert(0, TMP_DIR) # Aseguramos que Python encuentre los módulos aquí
    print(f"📂 CWD changed to: {os.getcwd()}")

# --- END VERCEL CONFIG ---

# AHORA sí es seguro importar Chainlit y FastAPI
from fastapi import FastAPI
from chainlit.utils import mount_chainlit

app = FastAPI()

# Montamos la aplicación. 
# Como ya cambiamos el directorio a /tmp, Chainlit encontrará 'app_chainlit.py' allí.
mount_chainlit(app=app, target="app_chainlit.py", path="/")

@app.get("/health")
def health():
    return {"status": "ok", "environment": "vercel"}