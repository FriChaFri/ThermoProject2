from __future__ import annotations

import base64
import json
import mimetypes
from pathlib import Path
from typing import Literal
from urllib import error, parse, request

from openai import OpenAI

from .config import Settings

ProviderName = Literal["openai", "gemini"]


def _normalize_text(text: str) -> str:
    return " ".join(text.split())


def _guess_mime_type(path: Path) -> str:
    mime_type, _ = mimetypes.guess_type(path.name)
    if mime_type:
        return mime_type
    if path.suffix.lower() in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if path.suffix.lower() == ".png":
        return "image/png"
    if path.suffix.lower() == ".webp":
        return "image/webp"
    if path.suffix.lower() == ".mp4":
        return "video/mp4"
    return "application/octet-stream"


class OpenAIEmbedder:
    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is missing from the environment.")
        self._client = OpenAI(api_key=settings.openai_api_key)
        self._settings = settings

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = self._client.embeddings.create(
            model=self._settings.openai_embedding_model,
            input=texts,
            dimensions=self._settings.openai_embedding_dimensions,
        )
        return [item.embedding for item in response.data]

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]


class OllamaEmbedder:
    def __init__(self, settings: Settings) -> None:
        self._model = settings.ollama_embedding_model
        self._context = settings.ollama_embedding_context
        self._url = parse.urljoin(settings.ollama_base_url.rstrip("/") + "/", "api/embed")

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        payload = {
            "model": self._model,
            "input": texts,
            "options": {"num_ctx": self._context},
        }
        req = request.Request(
            self._url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with request.urlopen(req, timeout=600) as response:
                data = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            payload = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Ollama embedding request failed: {payload}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"Ollama embedding request failed: {exc}") from exc
        embeddings = data.get("embeddings")
        if not embeddings:
            raise RuntimeError(f"Ollama embedding response did not include embeddings: {data}")
        return embeddings

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]


class GeminiEmbedder:
    def __init__(self, settings: Settings) -> None:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is missing from the environment.")
        self._api_key = settings.gemini_api_key
        self._model = settings.gemini_embedding_model
        self._dimensions = settings.gemini_embedding_dimensions

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_parts([{"text": text}]) for text in texts]

    def embed_documents(self, texts: list[str], titles: list[str]) -> list[list[float]]:
        payloads = [
            f"title: {title} | text: {_normalize_text(text)}"
            for title, text in zip(titles, texts, strict=True)
        ]
        return self.embed_texts(payloads)

    def embed_query(self, query: str) -> list[float]:
        return self._embed_parts([{"text": f"task: search result | query: {_normalize_text(query)}"}])

    def embed_image(self, path: Path) -> list[float]:
        return self._embed_file(path)

    def embed_video(self, path: Path) -> list[float]:
        return self._embed_file(path)

    def _embed_file(self, path: Path) -> list[float]:
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return self._embed_parts(
            [
                {
                    "inline_data": {
                        "mime_type": _guess_mime_type(path),
                        "data": encoded,
                    }
                }
            ]
        )

    def _embed_parts(self, parts: list[dict]) -> list[float]:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self._model}:embedContent?key={self._api_key}"
        )
        payload = {
            "content": {"parts": parts},
            "outputDimensionality": self._dimensions,
        }
        req = request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with request.urlopen(req, timeout=300) as response:
                data = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            payload = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Gemini embedding request failed: {payload}") from exc
        embedding = data.get("embedding", {}).get("values")
        if not embedding:
            raise RuntimeError(f"Gemini embedding response did not include values: {data}")
        return embedding
