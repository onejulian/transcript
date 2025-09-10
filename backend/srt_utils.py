from typing import Iterable, List, Dict


def _format_timestamp(seconds: float) -> str:
    ms_total = int(round(seconds * 1000))
    hours = ms_total // (3600 * 1000)
    ms_total %= 3600 * 1000
    minutes = ms_total // (60 * 1000)
    ms_total %= 60 * 1000
    secs = ms_total // 1000
    millis = ms_total % 1000
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def segments_to_srt(segments: Iterable[Dict]) -> str:
    lines: List[str] = []
    for idx, seg in enumerate(segments, start=1):
        start = float(seg.get("start", 0.0))
        end = float(seg.get("end", 0.0))
        text = (seg.get("text") or "").strip()
        lines.append(str(idx))
        lines.append(f"{_format_timestamp(start)} --> {_format_timestamp(end)}")
        lines.append(text)
        lines.append("")
    return "\n".join(lines).strip() + "\n"


