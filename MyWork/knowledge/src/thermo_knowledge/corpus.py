from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from .config import Settings
from .powerpoint import convert_pptx_to_markdown

TEXT_EXTENSIONS = {".md", ".txt"}
SUPPORTED_EXTENSIONS = {".md", ".txt", ".vtt", ".docx", ".pdf", ".pptx"}
SKIP_DIRS = {".git", "input", "__pycache__", "runtime", ".venv", "venv"}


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


def _hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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


def _prepare_upload_file(settings: Settings, source: Path) -> tuple[Path, bool]:
    runtime_sources = settings.runtime_dir / "prepared_sources"
    runtime_sources.mkdir(parents=True, exist_ok=True)
    relative = source.relative_to(settings.repo_root)
    safe_relative = Path(*relative.parts)
    if source.suffix.lower() == ".vtt":
        target = runtime_sources / safe_relative.with_suffix(".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_convert_vtt_to_markdown(source), encoding="utf-8")
        return target, True
    if source.suffix.lower() == ".docx":
        target = runtime_sources / safe_relative.with_suffix(".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_extract_docx(source), encoding="utf-8")
        return target, True
    if source.suffix.lower() == ".pdf":
        target = runtime_sources / safe_relative.with_suffix(".md")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_extract_pdf(source), encoding="utf-8")
        return target, True
    if source.suffix.lower() == ".pptx":
        target = convert_pptx_to_markdown(settings, source)
        return target, True
    return source, False


def discover_sources(settings: Settings) -> list[Path]:
    roots = [settings.repo_root / "Information", settings.repo_root / "MyWork"]
    found: list[Path] = []
    for root in roots:
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            try:
                relative = path.relative_to(settings.repo_root)
                if relative.parts[:2] == ("MyWork", "knowledge"):
                    continue
            except ValueError:
                pass
            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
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
                sha256=_hash_bytes(data),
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
