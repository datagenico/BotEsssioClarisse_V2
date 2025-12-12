#!/bin/bash

# Bash script to deploy to GitHub
# Uso: ./deploy.sh "mensaje de commit"

if [ -z "$1" ]; then
    echo "❌ Uso: ./deploy.sh \"mensaje de commit\""
    exit 1
fi

MESSAGE=$1

echo "🚀 Iniciando deployment..."

# 1. Stage all changes
echo "1️⃣ Agregando cambios..."
git add -A
if [ $? -ne 0 ]; then
    echo "❌ Error en git add"
    exit 1
fi

# 2. Commit
echo "2️⃣ Haciendo commit..."
git commit -m "$MESSAGE"
if [ $? -ne 0 ]; then
    echo "❌ Error en git commit"
    exit 1
fi

# 3. Push
echo "3️⃣ Haciendo push..."
git push origin main
if [ $? -ne 0 ]; then
    echo "❌ Error en git push"
    exit 1
fi

echo "✅ Deployment completado!"
echo "Verifica: https://github.com/TU-USUARIO/webhook_mcp"
