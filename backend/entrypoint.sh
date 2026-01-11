#!/bin/bash
set -e

# Usar PORT si está configurada, sino usar 8080
PORT=${PORT:-8080}

# Iniciar uvicorn en el puerto especificado
exec uvicorn main:app --host 0.0.0.0 --port "$PORT"
