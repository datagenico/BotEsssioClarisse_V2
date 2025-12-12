# -*- coding: utf-8 -*-
"""
Configuración centralizada del backend
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ASSISTANT_ID_ESSSIO = os.getenv("ASSISTANT_ID_ESSSIO")
ASSISTANT_ID_CLARISSSE = os.getenv("ASSISTANT_ID_CLARISSSE")
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")

# FastAPI Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
API_DEBUG = os.getenv("API_DEBUG", "False").lower() == "true"

# CORS Configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000").split(",")

# Validar variables requeridas
required_vars = ["OPENAI_API_KEY", "ASSISTANT_ID_ESSSIO", "ASSISTANT_ID_CLARISSSE"]
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    raise ValueError(f"Variables de entorno faltantes: {', '.join(missing_vars)}")

print("[CONFIG] Configuración cargada correctamente")
