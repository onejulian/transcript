## Transcriptor local con Whisper (faster-whisper)

Aplicación web (FastAPI + frontend estático) para transcribir audio/video en local usando `openai/whisper-large-v3` con `faster-whisper`.

### Requisitos

- Python 3.10+
- Windows 10/11 (probado). También funciona en macOS/Linux
- ffmpeg en PATH para soportar múltiples formatos
  - Windows: descarga estática desde `https://www.gyan.dev/ffmpeg/builds/` y añade `bin` al PATH
- Opcional GPU NVIDIA: CUDA/cuDNN instalados

### Instalación

```bash
python -m venv .venv
. .venv/Scripts/activate  # PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

### Ejecutar

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Abre `http://localhost:8000`. La UI permite subir archivo, transcribir y descargar `.srt`.

#### Alternativa: script en PowerShell

Desde PowerShell en la raíz del proyecto:

```powershell
# CPU por defecto (int8_float32)
./run.ps1

# GPU NVIDIA (float16 por defecto)
./run.ps1 -UseGPU

# Personalizar modelo, compute type y puerto
./run.ps1 -ModelPath "large-v3" -ComputeType "int8_float32" -Port 9000
```

#### Alternativa: script para Git Bash / WSL
### Docker

CPU (Dockerfile):

```bash
docker build -t transcript-app:cpu -f Dockerfile .
docker run --rm -p 8000:8000 \
  -e WHISPER_MODEL_PATH=large-v3 \
  -e WHISPER_DEVICE=cpu \
  -e WHISPER_COMPUTE_TYPE=int8_float32 \
  -v model-cache:/root/.cache \
  transcript-app:cpu
```

GPU (NVIDIA, Dockerfile.gpu):

```bash
docker build -t transcript-app:gpu -f Dockerfile.gpu .
docker run --rm -p 8000:8000 --gpus all \
  -e WHISPER_MODEL_PATH=large-v3 \
  -e WHISPER_DEVICE=cuda \
  -e WHISPER_COMPUTE_TYPE=float16 \
  -v model-cache:/root/.cache \
  transcript-app:gpu
```

docker-compose (CPU por defecto):

```bash
docker compose up --build
```

```bash
# CPU por defecto (int8_float32)
./run.sh

# GPU NVIDIA (float16 por defecto)
./run.sh --use-gpu

# Personalizar modelo, compute type y puerto
./run.sh --model-path "large-v3" --compute-type "int8_float32" --port 9000
```

### Variables de entorno

- `WHISPER_MODEL_PATH`: por defecto `large-v3`
- `WHISPER_DEVICE`: `auto` (defecto), `cpu`, `cuda`
- `WHISPER_COMPUTE_TYPE`: p.ej. `float16` (GPU), `int8_float32` (CPU)

PowerShell ejemplo:

```powershell
$env:WHISPER_DEVICE = "cuda"
$env:WHISPER_COMPUTE_TYPE = "float16"
```

### Endpoints

- `POST /api/transcribe` → JSON `{ text, segments, info }`
  - form-data: `file`, `language?`, `translate?`, `word_timestamps?`, `beam_size?`, `vad_filter?`, `temperature?`
- `POST /api/transcribe.srt` → descarga `.srt`

### Notas

- La primera carga del modelo tarda. Luego se reutiliza en memoria.
- Si usas CPU: prueba `WHISPER_COMPUTE_TYPE=int8_float32` para reducir RAM.
- Si usas GPU: `WHISPER_COMPUTE_TYPE=float16` suele ser óptimo.


