import os
import shutil
from fastapi import FastAPI
from chainlit.utils import mount_chainlit

# --- VERCEL DEPLOYMENT FIX ---
# Chainlit necesita acceso de escritura a la carpeta .chainlit y public.
# En Vercel (entorno de solo lectura), copiamos todo a /tmp y trabajamos desde allí.
if os.environ.get("VERCEL"):
    print("🚀 Detected Vercel environment. Configurando workspace en /tmp...")
    ROOT_DIR = os.getcwd()
    TMP_DIR = "/tmp/chainlit_app"
    
    # Limpiar ejecución previa si existe
    if os.path.exists(TMP_DIR):
        shutil.rmtree(TMP_DIR)
    os.makedirs(TMP_DIR)
    
    # Copiar carpetas esenciales de configuración y estáticos
    dirs_to_copy = [".chainlit", "public"]
    for dir_name in dirs_to_copy:
        src = os.path.join(ROOT_DIR, dir_name)
        dst = os.path.join(TMP_DIR, dir_name)
        if os.path.exists(src):
            shutil.copytree(src, dst)
            print(f"✅ Copied {dir_name} to {dst}")
    
    # Copiar el script de la aplicación para que esté disponible en el nuevo CWD
    # Esto es CRUCIAL para que mount_chainlit encuentre el target en el mismo directorio
    shutil.copy2(os.path.join(ROOT_DIR, "app_chainlit.py"), os.path.join(TMP_DIR, "app_chainlit.py"))
    
    # Copiar .env si existe
    if os.path.exists(".env"):
        shutil.copy2(".env", os.path.join(TMP_DIR, ".env"))

    # Cambiar el directorio de trabajo a /tmp
    os.chdir(TMP_DIR)
    print(f"📂 Changed CWD to: {os.getcwd()}")

# --- INICIALIZACIÓN DE LA APP ---

app = FastAPI()

# Montamos la aplicación Chainlit en la raíz
# 'target' es el nombre de tu archivo original con la lógica del chat
mount_chainlit(app=app, target="app_chainlit.py", path="/")