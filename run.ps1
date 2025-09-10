Param(
    [switch]$UseGPU = $false,
    [string]$ModelPath = "large-v3",
    [string]$ComputeType = "",
    [int]$Port = 8000,
    [string]$Host = "0.0.0.0",
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
if (-not $root) { $root = (Get-Location).Path }
Set-Location $root

function Ensure-Venv {
    $venvActivate = Join-Path $root ".venv/Scripts/Activate.ps1"
    $venvPython = Join-Path $root ".venv/Scripts/python.exe"
    if (Test-Path $venvPython) { return $venvPython }

    Write-Host "Creando entorno virtual (.venv)..." -ForegroundColor Cyan
    $hasPy = (Get-Command py -ErrorAction SilentlyContinue)
    if ($hasPy) {
        & py -3 -m venv .venv
    } else {
        $hasPython = (Get-Command python -ErrorAction SilentlyContinue)
        if ($hasPython) {
            & python -m venv .venv
        } else {
            throw "Python no encontrado. Instala Python 3.10+ y marca 'Add Python to PATH'."
        }
    }
    return (Join-Path $root ".venv/Scripts/python.exe")
}

$venvPython = Ensure-Venv

Write-Host "Instalando/actualizando dependencias..." -ForegroundColor Cyan
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r (Join-Path $root "requirements.txt")

# Configurar variables de entorno sólo para esta sesión
$env:WHISPER_MODEL_PATH = $ModelPath
if ($UseGPU) {
    $env:WHISPER_DEVICE = "cuda"
    if ([string]::IsNullOrEmpty($ComputeType)) { $ComputeType = "float16" }
} else {
    $env:WHISPER_DEVICE = "cpu"
    if ([string]::IsNullOrEmpty($ComputeType)) { $ComputeType = "int8_float32" }
}
if (-not [string]::IsNullOrEmpty($ComputeType)) {
    $env:WHISPER_COMPUTE_TYPE = $ComputeType
}

if (-not $NoBrowser) {
    Start-Process "http://localhost:$Port"
}

Write-Host "Iniciando servidor en http://localhost:$Port (Host=$Host)" -ForegroundColor Green
& $venvPython -m uvicorn backend.main:app --host $Host --port $Port --reload



