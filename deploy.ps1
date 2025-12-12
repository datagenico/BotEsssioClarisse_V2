# PowerShell script to deploy to GitHub
# Uso: .\deploy.ps1 "mensaje de commit"

param(
    [Parameter(Mandatory=$true)]
    [string]$Message
)

# Colores
$Green = [System.ConsoleColor]::Green
$Red = [System.ConsoleColor]::Red
$Yellow = [System.ConsoleColor]::Yellow

Write-Host "🚀 Iniciando deployment..." -ForegroundColor $Green

# 1. Stage all changes
Write-Host "1️⃣ Agregando cambios..." -ForegroundColor $Yellow
git add -A
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error en git add" -ForegroundColor $Red
    exit 1
}

# 2. Commit
Write-Host "2️⃣ Haciendo commit..." -ForegroundColor $Yellow
git commit -m $Message
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error en git commit" -ForegroundColor $Red
    exit 1
}

# 3. Push
Write-Host "3️⃣ Haciendo push..." -ForegroundColor $Yellow
git push origin main
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error en git push" -ForegroundColor $Red
    exit 1
}

Write-Host "✅ Deployment completado!" -ForegroundColor $Green
Write-Host "Verifica: https://github.com/TU-USUARIO/webhook_mcp" -ForegroundColor $Green
