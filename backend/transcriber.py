import os
from typing import Any, Dict, Iterable, List, Optional, Tuple

from faster_whisper import WhisperModel


_model_instance: Optional[WhisperModel] = None


def _get_env(key: str, default: Optional[str] = None) -> Optional[str]:
    value = os.environ.get(key)
    return value if value is not None and value != "" else default


def load_model() -> WhisperModel:
    global _model_instance
    if _model_instance is not None:
        return _model_instance

    model_size_or_path = _get_env("WHISPER_MODEL_PATH", "large-v3")
    device = _get_env("WHISPER_DEVICE", "auto")  # auto|cpu|cuda
    compute_type = _get_env("WHISPER_COMPUTE_TYPE", None)  # auto-detect if None

    kwargs: Dict[str, Any] = {
        "device": device,
    }

    if compute_type:
        kwargs["compute_type"] = compute_type

    _model_instance = WhisperModel(model_size_or_path, **kwargs)
    return _model_instance


def transcribe(
    audio_path: str,
    language: Optional[str] = None,
    translate: bool = False,
    beam_size: int = 5,
    vad_filter: bool = True,
    word_timestamps: bool = False,
    temperature: float = 0.0,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Ejecuta la transcripción y devuelve (segments, info).

    segments: lista de dicts con {id, start, end, text, words?}
    info: metadatos devueltos por faster-whisper
    """
    model = load_model()

    task = "translate" if translate else "transcribe"

    segments_iter, info = model.transcribe(
        audio_path,
        language=language,
        task=task,
        beam_size=beam_size,
        vad_filter=vad_filter,
        word_timestamps=word_timestamps,
        temperature=temperature,
    )

    segments_list: List[Dict[str, Any]] = []
    for seg in segments_iter:  # type: ignore[assignment]
        seg_dict: Dict[str, Any] = {
            "id": seg.id,
            "start": float(seg.start) if seg.start is not None else 0.0,
            "end": float(seg.end) if seg.end is not None else 0.0,
            "text": seg.text or "",
        }
        if word_timestamps and getattr(seg, "words", None):
            seg_dict["words"] = [
                {
                    "start": float(w.start) if w.start is not None else 0.0,
                    "end": float(w.end) if w.end is not None else 0.0,
                    "word": w.word,
                }
                for w in seg.words or []
            ]
        segments_list.append(seg_dict)

    return segments_list, {
        "language": info.language,
        "language_probability": float(info.language_probability),
        "duration": float(info.duration) if getattr(info, "duration", None) is not None else None,
    }



