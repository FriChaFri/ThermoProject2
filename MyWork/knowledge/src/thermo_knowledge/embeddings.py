from __future__ import annotations

import hashlib
import importlib.util
import math
from dataclasses import dataclass
from typing import Protocol

from .config import Settings


class Embedder(Protocol):
    vector_size: int

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    def embed_queries(self, texts: list[str]) -> list[list[float]]: ...


@dataclass(slots=True)
class MockEmbedder:
    vector_size: int = 64

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._encode_text(text) for text in texts]

    def embed_queries(self, texts: list[str]) -> list[list[float]]:
        return [self._encode_text(text) for text in texts]

    def _encode_text(self, text: str) -> list[float]:
        vector = [0.0] * self.vector_size
        tokens = text.lower().split()
        if not tokens:
            vector[0] = 1.0
            return vector
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = digest[0] % self.vector_size
            sign = 1.0 if digest[1] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


class NemotronEmbedder:
    vector_size = 4096

    def __init__(self, settings: Settings, batch_size: int = 4, max_length: int = 4096) -> None:
        self.settings = settings
        self.batch_size = batch_size
        self.max_length = max_length
        self._tokenizer = None
        self._model = None
        self._torch = None

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts, query_mode=False)

    def embed_queries(self, texts: list[str]) -> list[list[float]]:
        prepared = [
            f"Instruct: {self.settings.query_instruction}\nQuery: {text.strip()}"
            for text in texts
        ]
        return self._embed(prepared, query_mode=True)

    def _embed(self, texts: list[str], query_mode: bool) -> list[list[float]]:
        if not texts:
            return []
        self._load_model()
        assert self._tokenizer is not None
        assert self._model is not None
        torch = self._torch
        assert torch is not None

        vectors: list[list[float]] = []
        with torch.inference_mode():
            for start in range(0, len(texts), self.batch_size):
                batch = texts[start : start + self.batch_size]
                encoded = self._tokenizer(
                    text=batch,
                    max_length=self.max_length,
                    padding=True,
                    truncation=True,
                    return_tensors="pt",
                )
                input_device = self._input_device()
                encoded = {key: value.to(input_device) for key, value in encoded.items()}
                outputs = self._model(**encoded)
                batch_vectors = average_pool(
                    outputs.last_hidden_state,
                    encoded["attention_mask"],
                    torch=torch,
                )
                batch_vectors = torch.nn.functional.normalize(batch_vectors, p=2, dim=-1)
                vectors.extend(batch_vectors.detach().cpu().to(torch.float32).tolist())
        return vectors

    def _load_model(self) -> None:
        if self._model is not None and self._tokenizer is not None:
            return
        if importlib.util.find_spec("torch") is None:
            raise RuntimeError(
                "PyTorch is not installed. Install a CUDA-enabled torch wheel in the repo virtualenv first."
            )
        from transformers import AutoModel, AutoTokenizer
        import torch

        self._torch = torch
        attn_implementation = "flash_attention_2" if self._has_flash_attention(torch) else "eager"
        torch_dtype = self._pick_dtype(torch)
        device_map = "auto" if torch.cuda.is_available() else None

        self.settings.ensure_runtime_dirs()
        self._tokenizer = AutoTokenizer.from_pretrained(
            self.settings.model_name,
            trust_remote_code=True,
            padding_side="left",
        )
        self._model = AutoModel.from_pretrained(
            self.settings.model_name,
            trust_remote_code=True,
            torch_dtype=torch_dtype,
            attn_implementation=attn_implementation,
            device_map=device_map,
            offload_folder=str(self.settings.offload_dir),
            low_cpu_mem_usage=True,
        ).eval()
        if device_map is None:
            self._model = self._model.to("cpu")

    def _pick_dtype(self, torch) -> object:
        if torch.cuda.is_available():
            return torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        return torch.float32

    def _has_flash_attention(self, torch) -> bool:
        return torch.cuda.is_available() and importlib.util.find_spec("flash_attn") is not None

    def _input_device(self):
        assert self._model is not None
        hf_device_map = getattr(self._model, "hf_device_map", None)
        if hf_device_map:
            for mapped_device in hf_device_map.values():
                if isinstance(mapped_device, str) and mapped_device not in {"disk", "meta"}:
                    return mapped_device
        first_param = next(self._model.parameters())
        return first_param.device


def average_pool(last_hidden_state, attention_mask, torch):
    last_hidden_state = last_hidden_state.to(torch.float32)
    masked = last_hidden_state.masked_fill(~attention_mask[..., None].bool(), 0.0)
    return masked.sum(dim=1) / attention_mask.sum(dim=1)[..., None]


def build_embedder(settings: Settings, name: str) -> Embedder:
    if name == "mock":
        return MockEmbedder()
    if name == "nemotron":
        return NemotronEmbedder(settings=settings)
    raise ValueError(f"Unsupported embedder: {name}")
