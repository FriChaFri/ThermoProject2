from __future__ import annotations

import re
from pathlib import Path

from .schemas import DocumentContent, Section, TranscriptCue


TIMESTAMP_RE = re.compile(
    r"(?P<start>\d{2}:\d{2}:\d{2}\.\d{3})\s+-->\s+(?P<end>\d{2}:\d{2}:\d{2}\.\d{3})"
)
MARKDOWN_HEADING_RE = re.compile(r"^(#{1,6})\s+(?P<title>.+?)\s*$")


def extract_document(path: Path, repo_root: Path) -> DocumentContent:
    suffix = path.suffix.lower()
    rel_path = str(path.resolve().relative_to(repo_root.resolve()))

    if suffix == ".vtt":
        cues = parse_vtt(path.read_text(encoding="utf-8", errors="ignore"))
        return DocumentContent(
            source_path=str(path.resolve()),
            rel_path=rel_path,
            source_type="vtt",
            title=path.stem,
            sections=[],
            transcript_cues=cues,
        )

    if suffix in {".md", ".txt"}:
        text = path.read_text(encoding="utf-8", errors="ignore")
        sections, title = parse_text_sections(text, fallback_title=path.stem, markdown=(suffix == ".md"))
        return DocumentContent(
            source_path=str(path.resolve()),
            rel_path=rel_path,
            source_type=suffix.removeprefix("."),
            title=title,
            sections=sections,
            transcript_cues=[],
        )

    if suffix == ".docx":
        try:
            from docx import Document
        except ImportError as exc:
            raise RuntimeError("python-docx is required to index .docx files") from exc
        document = Document(path)
        text = "\n\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
        sections, title = parse_text_sections(text, fallback_title=path.stem, markdown=False)
        return DocumentContent(
            source_path=str(path.resolve()),
            rel_path=rel_path,
            source_type="docx",
            title=title,
            sections=sections,
            transcript_cues=[],
        )

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("pypdf is required to index .pdf files") from exc
        reader = PdfReader(str(path))
        sections = []
        for index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                sections.append(Section(heading=f"Page {index}", text=text))
        return DocumentContent(
            source_path=str(path.resolve()),
            rel_path=rel_path,
            source_type="pdf",
            title=path.stem,
            sections=sections,
            transcript_cues=[],
        )

    raise ValueError(f"Unsupported file type: {path}")


def parse_text_sections(text: str, fallback_title: str, markdown: bool) -> tuple[list[Section], str]:
    lines = text.splitlines()
    title = fallback_title
    sections: list[Section] = []
    current_heading: str | None = None
    buffer: list[str] = []

    def flush() -> None:
        joined = "\n".join(buffer).strip()
        if joined:
            sections.append(Section(heading=current_heading, text=joined))
        buffer.clear()

    for line in lines:
        stripped = line.strip()
        if markdown:
            match = MARKDOWN_HEADING_RE.match(stripped)
            if match:
                if title == fallback_title:
                    title = match.group("title")
                flush()
                current_heading = match.group("title")
                continue
        if not stripped:
            if buffer and buffer[-1] != "":
                buffer.append("")
            continue
        if title == fallback_title and stripped:
            title = stripped[:120]
        buffer.append(stripped)

    flush()
    if not sections:
        sections = [Section(heading=None, text=text.strip())]
    return sections, title


def parse_vtt(text: str) -> list[TranscriptCue]:
    cues: list[TranscriptCue] = []
    lines = [line.rstrip("\n") for line in text.splitlines()]
    current_start: float | None = None
    current_end: float | None = None
    current_text: list[str] = []

    def flush() -> None:
        nonlocal current_start, current_end, current_text
        joined = " ".join(part.strip() for part in current_text if part.strip()).strip()
        if current_start is not None and current_end is not None and joined:
            cues.append(
                TranscriptCue(
                    start_seconds=current_start,
                    end_seconds=current_end,
                    text=joined,
                )
            )
        current_start = None
        current_end = None
        current_text = []

    for raw_line in lines:
        line = raw_line.strip()
        if not line or line == "WEBVTT" or line.isdigit():
            if current_text:
                flush()
            continue
        match = TIMESTAMP_RE.match(line)
        if match:
            if current_text:
                flush()
            current_start = parse_timestamp(match.group("start"))
            current_end = parse_timestamp(match.group("end"))
            continue
        if current_start is not None:
            current_text.append(line)

    if current_text:
        flush()
    return cues


def parse_timestamp(value: str) -> float:
    hours, minutes, rest = value.split(":")
    seconds, milliseconds = rest.split(".")
    return (
        int(hours) * 3600
        + int(minutes) * 60
        + int(seconds)
        + int(milliseconds) / 1000.0
    )
