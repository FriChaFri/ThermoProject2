from __future__ import annotations

import hashlib
import uuid

from .schemas import ChunkRecord, DocumentContent, Section


def chunk_document(
    document: DocumentContent,
    target_words: int,
    overlap_words: int,
    transcript_target_seconds: int,
    transcript_min_seconds: int,
) -> list[ChunkRecord]:
    if document.transcript_cues:
        return chunk_transcript(document, target_words, transcript_target_seconds, transcript_min_seconds)
    return chunk_sections(document, target_words, overlap_words)


def chunk_sections(document: DocumentContent, target_words: int, overlap_words: int) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []
    position = 0
    for section in document.sections:
        paragraphs = [paragraph.strip() for paragraph in section.text.split("\n\n") if paragraph.strip()]
        if not paragraphs:
            continue
        start = 0
        while start < len(paragraphs):
            words = 0
            block: list[str] = []
            end = start
            while end < len(paragraphs):
                candidate = paragraphs[end]
                candidate_words = len(candidate.split())
                if block and words + candidate_words > target_words:
                    break
                block.append(candidate)
                words += candidate_words
                end += 1
            text = "\n\n".join(block).strip()
            chunks.append(
                build_chunk(
                    document=document,
                    section=section,
                    text=text,
                    position=position,
                )
            )
            position += 1
            if end >= len(paragraphs):
                break
            overlap_paragraphs = paragraph_overlap(paragraphs[start:end], overlap_words)
            start = max(end - overlap_paragraphs, start + 1)
    return chunks


def chunk_transcript(
    document: DocumentContent,
    target_words: int,
    transcript_target_seconds: int,
    transcript_min_seconds: int,
) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []
    cues = document.transcript_cues
    position = 0
    index = 0
    while index < len(cues):
        start_cue = cues[index]
        buffer = [start_cue]
        words = len(start_cue.text.split())
        cursor = index + 1
        while cursor < len(cues):
            duration = cues[cursor].end_seconds - start_cue.start_seconds
            if buffer and duration >= transcript_target_seconds and words >= target_words // 2:
                break
            next_cue = cues[cursor]
            buffer.append(next_cue)
            words += len(next_cue.text.split())
            duration = next_cue.end_seconds - start_cue.start_seconds
            cursor += 1
            if duration >= transcript_target_seconds or words >= target_words:
                break
        if len(buffer) == 1 and cursor < len(cues):
            while cursor < len(cues):
                next_cue = cues[cursor]
                buffer.append(next_cue)
                cursor += 1
                duration = next_cue.end_seconds - start_cue.start_seconds
                if duration >= transcript_min_seconds:
                    break
        text = " ".join(cue.text for cue in buffer).strip()
        end_cue = buffer[-1]
        chunks.append(
            build_chunk(
                document=document,
                section=Section(heading=document.title, text=text),
                text=text,
                position=position,
                start_seconds=start_cue.start_seconds,
                end_seconds=end_cue.end_seconds,
            )
        )
        position += 1
        index = max(cursor, index + 1)
    return chunks


def paragraph_overlap(paragraphs: list[str], target_overlap_words: int) -> int:
    count = 0
    words = 0
    for paragraph in reversed(paragraphs):
        words += len(paragraph.split())
        count += 1
        if words >= target_overlap_words:
            break
    return count


def build_chunk(
    document: DocumentContent,
    section: Section,
    text: str,
    position: int,
    start_seconds: float | None = None,
    end_seconds: float | None = None,
) -> ChunkRecord:
    timestamp_part = ""
    start_timestamp = None
    end_timestamp = None
    if start_seconds is not None and end_seconds is not None:
        start_timestamp = format_timestamp(start_seconds)
        end_timestamp = format_timestamp(end_seconds)
        timestamp_part = f"|{start_timestamp}|{end_timestamp}"
    digest = hashlib.sha1(
        f"{document.rel_path}|{section.heading}|{position}{timestamp_part}|{text}".encode("utf-8")
    ).hexdigest()
    chunk_id = str(uuid.uuid5(uuid.NAMESPACE_URL, digest))
    return ChunkRecord(
        chunk_id=chunk_id,
        source_path=document.source_path,
        rel_path=document.rel_path,
        source_type=document.source_type,
        title=document.title,
        section=section.heading,
        text=text,
        position=position,
        start_seconds=start_seconds,
        end_seconds=end_seconds,
        start_timestamp=start_timestamp,
        end_timestamp=end_timestamp,
    )


def format_timestamp(seconds: float) -> str:
    rounded = int(seconds)
    hours = rounded // 3600
    minutes = (rounded % 3600) // 60
    secs = rounded % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
