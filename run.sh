#!/usr/bin/env bash
set -euo pipefail

USE_GPU=false
MODEL_PATH="large-v3"
COMPUTE_TYPE=""
PORT=8000
HOST="0.0.0.0"
NO_BROWSER=false

usage() {
  cat <<EOF
Uso: ./run.sh [opciones]
  -g, --use-gpu           Usar GPU NVIDIA (cuda). Por defecto CPU
  -m, --model-path PATH   Ruta/tamaño del modelo (por defecto: large-v3)
  -c, --compute-type TYPE Compute type (p.ej. float16, int8_float32)
  -p, --port PORT         Puerto (por defecto: 8000)
  -H, --host HOST         Host (por defecto: 0.0.0.0)
  -n, --no-browser        No abrir el navegador
  -h, --help              Mostrar ayuda
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -g|--use-gpu) USE_GPU=true; shift ;;
    -m|--model-path) MODEL_PATH="$2"; shift 2 ;;
    -c|--compute-type) COMPUTE_TYPE="$2"; shift 2 ;;
    -p|--port) PORT="$2"; shift 2 ;;
    -H|--host) HOST="$2"; shift 2 ;;
    -n|--no-browser) NO_BROWSER=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Opción desconocida: $1"; usage; exit 1 ;;
  esac
done

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

pick_python() {
  if command -v py >/dev/null 2>&1; then
    echo "py -3"
  elif command -v python3 >/dev/null 2>&1; then
    echo "python3"
  elif command -v python >/dev/null 2>&1; then
    echo "python"
  else
    echo ""
  fi
}

PY_CMD="$(pick_python)"
if [[ -z "$PY_CMD" ]]; then
  echo "Python no encontrado. Instala Python 3.10+ y añádelo al PATH." >&2
  exit 1
fi

if [[ ! -d .venv ]]; then
  echo "Creando entorno virtual (.venv)..."
  eval $PY_CMD -m venv .venv
fi

if [[ -f .venv/Scripts/activate ]]; then
  # shellcheck disable=SC1091
  source .venv/Scripts/activate
elif [[ -f .venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
else
  echo "No se encontró el script de activación del venv (.venv)." >&2
  exit 1
fi

python -m pip install --upgrade pip
python -m pip install -r "requirements.txt"

export WHISPER_MODEL_PATH="$MODEL_PATH"
if $USE_GPU; then
  export WHISPER_DEVICE="cuda"
  if [[ -z "$COMPUTE_TYPE" ]]; then COMPUTE_TYPE="float16"; fi
else
  export WHISPER_DEVICE="cpu"
  if [[ -z "$COMPUTE_TYPE" ]]; then COMPUTE_TYPE="int8_float32"; fi
fi
if [[ -n "$COMPUTE_TYPE" ]]; then export WHISPER_COMPUTE_TYPE="$COMPUTE_TYPE"; fi

if ! $NO_BROWSER; then
  if command -v explorer.exe >/dev/null 2>&1; then
    explorer.exe "http://localhost:$PORT" >/dev/null 2>&1 &
  fi
fi

echo "Iniciando servidor en http://localhost:$PORT (Host=$HOST)"
exec python -m uvicorn backend.main:app --host "$HOST" --port "$PORT" --reload



