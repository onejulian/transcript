from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class WordTimestamp(BaseModel):
    start: float
    end: float
    word: str


class Segment(BaseModel):
    id: int
    start: float
    end: float
    text: str
    words: Optional[List[WordTimestamp]] = None


class TranscriptionRequest(BaseModel):
    language: Optional[str] = Field(None, description="Código ISO 639-1, ej. 'es', 'en'")
    translate: bool = False
    word_timestamps: bool = False
    beam_size: int = 5
    vad_filter: bool = True
    temperature: float = 0.0


class TranscriptionResponse(BaseModel):
    text: str
    segments: List[Segment]
    info: Dict[str, Any]



