from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .config import Settings


@dataclass
class VideoSegment:
    clip_path: Path
    segment_index: int
    start_seconds: float
    end_seconds: float


def _video_cache_dir(settings: Settings, source: Path) -> Path:
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    target = settings.runtime_dir / "video_segments" / digest
    target.mkdir(parents=True, exist_ok=True)
    return target


def probe_video_duration(source: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(source),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    payload = json.loads(result.stdout)
    return float(payload["format"]["duration"])


def segment_video(settings: Settings, source: Path) -> list[VideoSegment]:
    segment_seconds = max(5, settings.video_segment_seconds)
    duration = probe_video_duration(source)
    cache_dir = _video_cache_dir(settings, source)
    segments: list[VideoSegment] = []
    segment_index = 1
    start = 0.0
    while start < duration:
        end = min(duration, start + segment_seconds)
        clip_path = cache_dir / f"segment-{segment_index:03d}.mp4"
        if not clip_path.exists() or clip_path.stat().st_mtime < source.stat().st_mtime:
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    f"{start:.3f}",
                    "-i",
                    str(source),
                    "-t",
                    f"{end - start:.3f}",
                    "-vf",
                    "scale=min(640\\,iw):-2",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "30",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "64k",
                    "-movflags",
                    "+faststart",
                    str(clip_path),
                ],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        segments.append(
            VideoSegment(
                clip_path=clip_path,
                segment_index=segment_index,
                start_seconds=round(start, 3),
                end_seconds=round(end, 3),
            )
        )
        segment_index += 1
        start = end
    return segments
