from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from tempfile import NamedTemporaryFile
import os
from typing import Optional
import json

from .transcriber import transcribe, load_model
from .srt_utils import segments_to_srt
from .schemas import TranscriptionResponse
from .static_mount import mount_frontend

app = FastAPI(title="Transcriptor Whisper (local)")

# CORS básico; ajustar origins según necesidad del entorno local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


# Placeholder para compilar/arrancar el servidor; la lógica real de transcripción
# se agregará en el servicio dedicado y el endpoint /api/transcribe.
@app.post("/api/transcribe", response_model=TranscriptionResponse)
async def transcribe_endpoint(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None),
    translate: bool = Form(False),
    word_timestamps: bool = Form(False),
    beam_size: int = Form(5),
    vad_filter: bool = Form(True),
    temperature: float = Form(0.0),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Archivo no proporcionado")

    suffix = os.path.splitext(file.filename)[1] or ".tmp"
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        segments, info = transcribe(
            tmp_path,
            language=language,
            translate=translate,
            beam_size=beam_size,
            vad_filter=vad_filter,
            word_timestamps=word_timestamps,
            temperature=temperature,
        )
    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass

    text = " ".join(s.get("text", "").strip() for s in segments).strip()
    return TranscriptionResponse(text=text, segments=segments, info=info)


@app.post("/api/transcribe.srt")
async def transcribe_srt_endpoint(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None),
    translate: bool = Form(False),
    beam_size: int = Form(5),
    vad_filter: bool = Form(True),
    temperature: float = Form(0.0),
):
    suffix = os.path.splitext(file.filename or "audio")[1] or ".tmp"
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        segments, _ = transcribe(
            tmp_path,
            language=language,
            translate=translate,
            beam_size=beam_size,
            vad_filter=vad_filter,
            word_timestamps=False,
            temperature=temperature,
        )
    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass

    srt_text = segments_to_srt(segments)
    return StreamingResponse(
        iter([srt_text.encode("utf-8")]),
        media_type="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="transcription.srt"'
        },
    )



@app.post("/api/transcribe.stream")
async def transcribe_stream_endpoint(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None),
    translate: bool = Form(False),
    word_timestamps: bool = Form(False),
    beam_size: int = Form(5),
    vad_filter: bool = Form(True),
    temperature: float = Form(0.0),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Archivo no proporcionado")

    suffix = os.path.splitext(file.filename)[1] or ".tmp"
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    def iterator():
        try:
            model = load_model()
            task = "translate" if translate else "transcribe"
            segments_iter, info = model.transcribe(
                tmp_path,
                language=language,
                task=task,
                beam_size=beam_size,
                vad_filter=vad_filter,
                word_timestamps=word_timestamps,
                temperature=temperature,
            )
            for seg in segments_iter:  # type: ignore[assignment]
                payload = {
                    "type": "segment",
                    "segment": {
                        "id": seg.id,
                        "start": float(seg.start) if seg.start is not None else 0.0,
                        "end": float(seg.end) if seg.end is not None else 0.0,
                        "text": seg.text or "",
                    },
                }
                yield (json.dumps(payload) + "\n").encode("utf-8")
            done_payload = {
                "type": "done",
                "info": {
                    "language": info.language,
                    "language_probability": float(info.language_probability),
                    "duration": float(info.duration) if getattr(info, "duration", None) is not None else None,
                },
            }
            yield (json.dumps(done_payload) + "\n").encode("utf-8")
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass

    return StreamingResponse(iterator(), media_type="application/x-ndjson")


mount_frontend(app)