from __future__ import annotations

import base64
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from openai import OpenAI
from xml.etree import ElementTree as ET

from .config import Settings

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def _clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _prepared_markdown_path(settings: Settings, source: Path) -> Path:
    runtime_sources = settings.runtime_dir / "prepared_sources"
    runtime_sources.mkdir(parents=True, exist_ok=True)
    relative = source.relative_to(settings.repo_root)
    target = runtime_sources / relative.with_suffix(".md")
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def _prepared_pdf_path(settings: Settings, source: Path) -> Path:
    runtime_sources = settings.runtime_dir / "prepared_sources"
    runtime_sources.mkdir(parents=True, exist_ok=True)
    relative = source.relative_to(settings.repo_root)
    target = runtime_sources / relative.with_suffix(".pdf")
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def _load_relationship_map(zf: ZipFile, rel_path: str) -> dict[str, str]:
    try:
        root = ET.fromstring(zf.read(rel_path))
    except KeyError:
        return {}
    rels: dict[str, str] = {}
    for rel in root:
        rel_id = rel.attrib.get("Id")
        target = rel.attrib.get("Target")
        if rel_id and target:
            rels[rel_id] = target
    return rels


def _resolve_notes_path(slide_path: str, target: str) -> str:
    base_dir = PurePosixPath(slide_path).parent
    return str(base_dir.joinpath(target))


def _extract_text_from_xml(xml_bytes: bytes) -> str:
    root = ET.fromstring(xml_bytes)
    pieces = []
    for node in root.findall(".//a:t", NS):
        if node.text and node.text.strip():
            pieces.append(node.text.strip())
    return _clean_text("\n".join(pieces))


def _extract_slide_records(source: Path) -> list[dict[str, str]]:
    slides: list[dict[str, str]] = []
    with ZipFile(source) as zf:
        slide_paths = sorted(
            name
            for name in zf.namelist()
            if name.startswith("ppt/slides/slide") and name.endswith(".xml")
        )
        slide_paths = sorted((Path(name) for name in slide_paths), key=_slide_sort_key)
        for index, slide_path_obj in enumerate(slide_paths, start=1):
            slide_path = slide_path_obj.as_posix()
            slide_text = _extract_text_from_xml(zf.read(slide_path))
            rel_path = (
                slide_path_obj.parent
                / "_rels"
                / f"{slide_path_obj.name}.rels"
            ).as_posix()
            rels = _load_relationship_map(zf, rel_path)
            notes_text = ""
            for rel_id, target in rels.items():
                if "notesSlide" not in target:
                    continue
                notes_path = _resolve_notes_path(slide_path, target)
                try:
                    notes_text = _extract_text_from_xml(zf.read(notes_path))
                except KeyError:
                    notes_text = ""
                if notes_text:
                    break
            slides.append(
                {
                    "slide_number": str(index),
                    "slide_text": slide_text,
                    "speaker_notes": notes_text,
                }
            )
    return slides


def convert_pptx_to_markdown(settings: Settings, source: Path) -> Path:
    target = _prepared_markdown_path(settings, source)
    slides = _extract_slide_records(source)
    lines = [
        "# PowerPoint Export",
        "",
        f"Source: `{source.name}`",
        f"Relative path: `{source.relative_to(settings.repo_root)}`",
        "",
    ]
    for slide in slides:
        slide_number = slide["slide_number"]
        slide_text = slide["slide_text"] or "[No extracted slide text]"
        lines.extend(
            [
                f"## Slide {slide_number}",
                "",
                "### Slide Text",
                slide_text,
                "",
            ]
        )
        if slide["speaker_notes"]:
            lines.extend(
                [
                    "### Speaker Notes",
                    slide["speaker_notes"],
                    "",
                ]
            )
        lines.extend(
            [
                "### Visual Summary",
                f"[Pending multimodal visual summary for slide {slide_number}]",
                "",
            ]
        )
    target.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return target


def ensure_slide_pdf(settings: Settings, source: Path) -> Path:
    target = _prepared_pdf_path(settings, source)
    if target.exists() and target.stat().st_mtime >= source.stat().st_mtime:
        return target
    with TemporaryDirectory() as tmpdir:
        subprocess.run(
            [
                "libreoffice",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                tmpdir,
                str(source),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        generated = Path(tmpdir) / f"{source.stem}.pdf"
        if not generated.exists():
            raise RuntimeError(f"Expected PDF export for {source} was not created.")
        target.write_bytes(generated.read_bytes())
    return target


def _slide_image_dir(settings: Settings, source: Path) -> Path:
    relative = source.relative_to(settings.repo_root)
    target = settings.runtime_dir / "prepared_sources" / relative.with_suffix("")
    target.mkdir(parents=True, exist_ok=True)
    return target / "slide_images"


def _slide_sort_key(path: Path) -> tuple[int, str]:
    match = re.search(r"(\d+)$", path.stem)
    if not match:
        return (10**9, path.name)
    return (int(match.group(1)), path.name)


def render_slide_images(settings: Settings, source: Path) -> list[Path]:
    pdf_path = ensure_slide_pdf(settings, source)
    image_dir = _slide_image_dir(settings, source)
    image_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(image_dir.glob("slide-*.png"), key=_slide_sort_key)
    if existing and max(path.stat().st_mtime for path in existing) >= pdf_path.stat().st_mtime:
        return existing
    prefix = image_dir / "slide"
    subprocess.run(
        [
            "pdftoppm",
            "-png",
            "-r",
            "180",
            str(pdf_path),
            str(prefix),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    rendered = sorted(image_dir.glob("slide-*.png"), key=_slide_sort_key)
    if not rendered:
        raise RuntimeError(f"No slide images were rendered for {source}.")
    return rendered


def _vision_cache_dir(settings: Settings, source: Path) -> Path:
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    target = settings.runtime_dir / "vision_cache" / digest
    target.mkdir(parents=True, exist_ok=True)
    return target


def _summarize_slide_image(client: OpenAI, image_path: Path) -> str:
    encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": (
                            "Summarize this PowerPoint slide for semantic retrieval. "
                            "Capture diagrams, plots, tables, equations, labels, and any visible text "
                            "that would help someone later search for the slide. Keep it concise but specific."
                        ),
                    },
                    {
                        "type": "input_image",
                        "image_url": f"data:image/png;base64,{encoded}",
                    },
                ],
            }
        ],
    )
    return _clean_text(response.output_text)


def enrich_pptx_markdown(
    settings: Settings,
    client: OpenAI,
    source: Path,
    markdown_path: Path,
) -> bool:
    slide_images = render_slide_images(settings, source)
    cache_dir = _vision_cache_dir(settings, source)
    markdown = markdown_path.read_text(encoding="utf-8")
    changed = False
    for index, image_path in enumerate(slide_images, start=1):
        cache_path = cache_dir / f"slide-{index:03d}.json"
        if cache_path.exists():
            payload = json.loads(cache_path.read_text(encoding="utf-8"))
            summary = payload["summary"]
        else:
            summary = _summarize_slide_image(client, image_path)
            cache_path.write_text(json.dumps({"summary": summary}, indent=2), encoding="utf-8")
        placeholder = f"[Pending multimodal visual summary for slide {index}]"
        if placeholder in markdown:
            markdown = markdown.replace(placeholder, summary, 1)
            changed = True
    if changed:
        markdown_path.write_text(markdown, encoding="utf-8")
    return changed
