from __future__ import annotations

import json
from dataclasses import dataclass

from .config import Settings
from .indexer import KnowledgeIndex


@dataclass(slots=True)
class EvaluationResult:
    case_id: str
    query: str
    matched: bool
    first_hit_rank: int | None
    expected_rel_paths: list[str]


def run_evaluation(index: KnowledgeIndex, top_k: int, embedder_name: str) -> tuple[list[EvaluationResult], dict]:
    cases = json.loads(index.settings.eval_path.read_text(encoding="utf-8"))
    results: list[EvaluationResult] = []
    for case in cases:
        hits = index.search(case["query"], top_k=top_k, embedder_name=embedder_name)
        first_rank = None
        for rank, hit in enumerate(hits, start=1):
            if any(expected in hit.rel_path for expected in case["expected_rel_paths"]):
                first_rank = rank
                break
        results.append(
            EvaluationResult(
                case_id=case["id"],
                query=case["query"],
                matched=first_rank is not None,
                first_hit_rank=first_rank,
                expected_rel_paths=case["expected_rel_paths"],
            )
        )
    matched = sum(1 for result in results if result.matched)
    mean_reciprocal_rank = sum(1 / result.first_hit_rank for result in results if result.first_hit_rank) / max(len(results), 1)
    summary = {
        "cases": len(results),
        "matched": matched,
        "recall_at_k": matched / max(len(results), 1),
        "mrr": mean_reciprocal_rank,
        "embedder": embedder_name,
        "top_k": top_k,
    }
    return results, summary
