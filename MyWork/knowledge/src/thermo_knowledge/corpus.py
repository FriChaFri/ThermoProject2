from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from docx import Document
from pypdf import PdfReader

from .config import Settings
from .powerpoint import convert_pptx_to_markdown

ChunkProfile = Literal["current", "large", "full"]

TEXT_EXTENSIONS = {".md", ".txt"}
SUPPORTED_EXTENSIONS = {".md", ".txt", ".vtt", ".docx", ".pdf", ".pptx"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm"}
SKIP_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    "input",
    "node_modules",
    "runtime",
    "venv",
}


@dataclass
class SourceDocument:
    source_path: str
    upload_path: str
    relative_path: str
    source_type: str
    title: str
    bytes: int
    sha256: str
    needs_conversion: bool


@dataclass
class TextChunk:
    relative_path: str
    source_type: str
    title: str
    sha256: str
    chunk_index: int
    text: str


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_file(path: Path) -> str:
    return hash_bytes(path.read_bytes())


def _clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def _extract_docx(path: Path) -> str:
    doc = Document(path)
    parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return _clean_text("\n\n".join(parts))


def _extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return _clean_text("\n\n".join(pages))


def _convert_vtt_to_markdown(path: Path) -> str:
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    out: list[str] = [f"# Transcript Export\n", f"Source: `{path.name}`\n"]
    cue_time = None
    cue_lines: list[str] = []
    for raw_line in lines:
        line = raw_line.strip("\ufeff").strip()
        if not line or line == "WEBVTT" or line.isdigit():
            continue
        if "-->" in line:
            if cue_time and cue_lines:
                out.append(f"\n## {cue_time}\n")
                out.append(_clean_text(" ".join(cue_lines)))
            cue_time = line
            cue_lines = []
            continue
        cue_lines.append(line)
    if cue_time and cue_lines:
        out.append(f"\n## {cue_time}\n")
        out.append(_clean_text(" ".join(cue_lines)))
    return "".join(out).strip() + "\n"


def _iter_roots(settings: Settings) -> list[Path]:
    return [settings.repo_root / "Information", settings.repo_root / "MyWork"]


def _is_supported_path(path: Path) -> bool:
    return not any(part in SKIP_DIRS for part in path.parts)


def _prepare_upload_file(settings: Settings, source: Path) -> tuple[Path, bool]:
    runtime_sources = settings.runtime_dir / "prepared_sources"
    runtime_sources.mkdir(parents=True, exist_ok=True)
    relative = source.relative_to(settings.repo_root)
    safe_relative = Path(*relative.parts)
    suffix = source.suffix.lower()
    if suffix == ".vtt":
        target = runtime_sources / safe_relative.with_suffix(".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_convert_vtt_to_markdown(source), encoding="utf-8")
        return target, True
    if suffix == ".docx":
        target = runtime_sources / safe_relative.with_suffix(".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_extract_docx(source), encoding="utf-8")
        return target, True
    if suffix == ".pdf":
        target = runtime_sources / safe_relative.with_suffix(".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_extract_pdf(source), encoding="utf-8")
        return target, True
    if suffix == ".pptx":
        target = convert_pptx_to_markdown(settings, source)
        return target, True
    return source, False


def discover_sources(settings: Settings) -> list[Path]:
    found: list[Path] = []
    for root in _iter_roots(settings):
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if not _is_supported_path(path):
                continue
            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue
            found.append(path)
    return sorted(found)


def discover_image_sources(settings: Settings) -> list[Path]:
    found: list[Path] = []
    for root in _iter_roots(settings):
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if not _is_supported_path(path):
                continue
            if path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            found.append(path)
    return sorted(found)


def discover_video_sources(settings: Settings) -> list[Path]:
    found: list[Path] = []
    for root in _iter_roots(settings):
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if not _is_supported_path(path):
                continue
            if path.suffix.lower() not in VIDEO_EXTENSIONS:
                continue
            found.append(path)
    return sorted(found)


def build_manifest(settings: Settings) -> list[SourceDocument]:
    manifest: list[SourceDocument] = []
    for path in discover_sources(settings):
        upload_path, converted = _prepare_upload_file(settings, path)
        data = upload_path.read_bytes()
        manifest.append(
            SourceDocument(
                source_path=str(path),
                upload_path=str(upload_path),
                relative_path=str(path.relative_to(settings.repo_root)),
                source_type=path.suffix.lower().lstrip("."),
                title=path.stem,
                bytes=len(data),
                sha256=hash_bytes(data),
                needs_conversion=converted,
            )
        )
    return manifest


def write_manifest(settings: Settings, manifest: list[SourceDocument]) -> Path:
    settings.runtime_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = settings.runtime_dir / "manifest.json"
    payload = {
        "count": len(manifest),
        "documents": [asdict(item) for item in manifest],
    }
    manifest_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return manifest_path


def _split_paragraphs(text: str) -> list[str]:
    paragraphs = [part.strip() for part in re.split(r"\n{2,}", text) if part.strip()]
    return paragraphs or [text.strip()]


def _hard_split(text: str, chunk_size: int) -> list[str]:
    parts: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        piece = text[start:end].strip()
        if piece:
            parts.append(piece)
        start = end
    return parts


def chunk_text(text: str, chunk_size: int = 1400, overlap: int = 150) -> list[str]:
    cleaned = _clean_text(text).strip()
    if not cleaned:
        return []
    raw_chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for paragraph in _split_paragraphs(cleaned):
        pieces = [paragraph] if len(paragraph) <= chunk_size else _hard_split(paragraph, chunk_size)
        for piece in pieces:
            addition = len(piece) + (2 if current else 0)
            if current and current_len + addition > chunk_size:
                raw_chunks.append("\n\n".join(current).strip())
                current = []
                current_len = 0
            current.append(piece)
            current_len += len(piece) + (2 if current_len else 0)
    if current:
        raw_chunks.append("\n\n".join(current).strip())

    if overlap <= 0 or len(raw_chunks) < 2:
        return raw_chunks

    chunks: list[str] = [raw_chunks[0]]
    for raw in raw_chunks[1:]:
        prefix = chunks[-1][-overlap:].strip()
        if prefix and not raw.startswith(prefix):
            raw = f"{prefix}\n\n{raw}".strip()
        chunks.append(raw)
    return chunks


def chunk_text_for_profile(text: str, profile: ChunkProfile) -> list[str]:
    if profile == "current":
        return chunk_text(text, chunk_size=1400, overlap=150)
    if profile == "large":
        return chunk_text(text, chunk_size=8000, overlap=600)
    if profile == "full":
        cleaned = _clean_text(text).strip()
        return [cleaned] if cleaned else []
    raise ValueError(f"Unsupported chunk profile: {profile}")


def build_text_chunks(
    settings: Settings,
    manifest: list[SourceDocument],
    profile: ChunkProfile = "current",
) -> list[TextChunk]:
    chunks: list[TextChunk] = []
    for item in manifest:
        path = Path(item.upload_path)
        text = path.read_text(encoding="utf-8", errors="ignore")
        for index, chunk in enumerate(chunk_text_for_profile(text, profile), start=1):
            chunks.append(
                TextChunk(
                    relative_path=item.relative_path,
                    source_type=item.source_type,
                    title=item.title,
                    sha256=item.sha256,
                    chunk_index=index,
                    text=chunk,
                )
            )
    return chunks
