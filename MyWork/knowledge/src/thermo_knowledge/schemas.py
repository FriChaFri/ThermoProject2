from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class Section:
    heading: str | None
    text: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class TranscriptCue:
    start_seconds: float
    end_seconds: float
    text: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class DocumentContent:
    source_path: str
    rel_path: str
    source_type: str
    title: str
    sections: list[Section]
    transcript_cues: list[TranscriptCue]

    def to_dict(self) -> dict:
        return {
            "source_path": self.source_path,
            "rel_path": self.rel_path,
            "source_type": self.source_type,
            "title": self.title,
            "sections": [section.to_dict() for section in self.sections],
            "transcript_cues": [cue.to_dict() for cue in self.transcript_cues],
        }


@dataclass(slots=True)
class ChunkRecord:
    chunk_id: str
    source_path: str
    rel_path: str
    source_type: str
    title: str
    section: str | None
    text: str
    position: int
    start_seconds: float | None = None
    end_seconds: float | None = None
    start_timestamp: str | None = None
    end_timestamp: str | None = None

    def to_payload(self) -> dict:
        return {
            "chunk_id": self.chunk_id,
            "source_path": self.source_path,
            "rel_path": self.rel_path,
            "source_type": self.source_type,
            "title": self.title,
            "section": self.section,
            "text": self.text,
            "position": self.position,
            "start_seconds": self.start_seconds,
            "end_seconds": self.end_seconds,
            "start_timestamp": self.start_timestamp,
            "end_timestamp": self.end_timestamp,
        }


@dataclass(slots=True)
class SearchHit:
    chunk_id: str
    score: float
    rel_path: str
    title: str
    section: str | None
    source_type: str
    snippet: str
    position: int
    start_timestamp: str | None = None
    end_timestamp: str | None = None
    source_path: str | None = None
    dense_rank: int | None = None
    lexical_rank: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)
