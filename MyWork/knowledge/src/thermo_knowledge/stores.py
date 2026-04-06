from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .schemas import ChunkRecord, SearchHit


class LexicalStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self._initialize()

    def _initialize(self) -> None:
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                source_path TEXT NOT NULL,
                rel_path TEXT NOT NULL,
                source_type TEXT NOT NULL,
                title TEXT NOT NULL,
                section TEXT,
                text TEXT NOT NULL,
                position INTEGER NOT NULL,
                start_timestamp TEXT,
                end_timestamp TEXT
            )
            """
        )
        self.connection.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS chunk_fts USING fts5(
                chunk_id UNINDEXED,
                rel_path UNINDEXED,
                title,
                section,
                text
            )
            """
        )
        self.connection.commit()

    def reset(self) -> None:
        self.connection.close()
        if self.db_path.exists():
            self.db_path.unlink()
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self._initialize()

    def upsert(self, chunks: list[ChunkRecord]) -> None:
        with self.connection:
            for chunk in chunks:
                self.connection.execute("DELETE FROM chunk_fts WHERE chunk_id = ?", (chunk.chunk_id,))
                self.connection.execute(
                    """
                    INSERT OR REPLACE INTO chunks (
                        chunk_id, source_path, rel_path, source_type, title, section, text, position,
                        start_timestamp, end_timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        chunk.chunk_id,
                        chunk.source_path,
                        chunk.rel_path,
                        chunk.source_type,
                        chunk.title,
                        chunk.section,
                        chunk.text,
                        chunk.position,
                        chunk.start_timestamp,
                        chunk.end_timestamp,
                    ),
                )
                self.connection.execute(
                    "INSERT INTO chunk_fts (chunk_id, rel_path, title, section, text) VALUES (?, ?, ?, ?, ?)",
                    (chunk.chunk_id, chunk.rel_path, chunk.title, chunk.section or "", chunk.text),
                )

    def delete(self, chunk_ids: list[str]) -> None:
        if not chunk_ids:
            return
        placeholders = ",".join("?" for _ in chunk_ids)
        with self.connection:
            self.connection.execute(
                f"DELETE FROM chunk_fts WHERE chunk_id IN ({placeholders})",
                chunk_ids,
            )
            self.connection.execute(
                f"DELETE FROM chunks WHERE chunk_id IN ({placeholders})",
                chunk_ids,
            )

    def search(self, query: str, limit: int, path_prefix: str | None = None) -> list[tuple[str, float]]:
        fts_query = build_fts_query(query)
        sql = """
            SELECT c.chunk_id, bm25(chunk_fts) AS score
            FROM chunk_fts
            JOIN chunks c ON c.chunk_id = chunk_fts.chunk_id
            WHERE chunk_fts MATCH ?
        """
        params: list[object] = [fts_query]
        if path_prefix:
            sql += " AND c.rel_path LIKE ?"
            params.append(f"{path_prefix}%")
        sql += " ORDER BY score LIMIT ?"
        params.append(limit)
        rows = self.connection.execute(sql, params).fetchall()
        return [(row["chunk_id"], float(row["score"])) for row in rows]

    def get_chunk(self, chunk_id: str) -> SearchHit | None:
        row = self.connection.execute(
            """
            SELECT chunk_id, source_path, rel_path, source_type, title, section, text, position,
                   start_timestamp, end_timestamp
            FROM chunks
            WHERE chunk_id = ?
            """,
            (chunk_id,),
        ).fetchone()
        if row is None:
            return None
        return row_to_hit(row, score=0.0)

    def get_neighbors(self, chunk_id: str, window: int) -> list[SearchHit]:
        row = self.connection.execute(
            "SELECT rel_path, position FROM chunks WHERE chunk_id = ?",
            (chunk_id,),
        ).fetchone()
        if row is None:
            return []
        rows = self.connection.execute(
            """
            SELECT chunk_id, source_path, rel_path, source_type, title, section, text, position,
                   start_timestamp, end_timestamp
            FROM chunks
            WHERE rel_path = ? AND position BETWEEN ? AND ?
            ORDER BY position
            """,
            (row["rel_path"], row["position"] - window, row["position"] + window),
        ).fetchall()
        return [row_to_hit(candidate, score=0.0) for candidate in rows]

    def count_chunks(self) -> int:
        row = self.connection.execute("SELECT COUNT(*) AS count FROM chunks").fetchone()
        return int(row["count"])

    def close(self) -> None:
        self.connection.close()


def build_fts_query(query: str) -> str:
    tokens = []
    for token in query.replace('"', " ").split():
        cleaned = "".join(char for char in token if char.isalnum() or char in {"_", "-"})
        if cleaned:
            tokens.append(f'"{cleaned}"')
    if not tokens:
        return '""'
    return " OR ".join(tokens)


def row_to_hit(row: sqlite3.Row, score: float) -> SearchHit:
    snippet = row["text"].replace("\n", " ").strip()
    return SearchHit(
        chunk_id=row["chunk_id"],
        score=score,
        rel_path=row["rel_path"],
        title=row["title"],
        section=row["section"],
        source_type=row["source_type"],
        snippet=snippet[:280],
        position=int(row["position"]),
        start_timestamp=row["start_timestamp"],
        end_timestamp=row["end_timestamp"],
        source_path=row["source_path"],
    )


class ManifestStore:
    def __init__(self, manifest_path: Path) -> None:
        self.manifest_path = manifest_path

    def load(self) -> dict:
        if not self.manifest_path.exists():
            return {"version": 1, "files": {}}
        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def save(self, data: dict) -> None:
        self.manifest_path.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
