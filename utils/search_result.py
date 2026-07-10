from dataclasses import dataclass


@dataclass
class SearchResult:

    chunk_id: str

    text: str

    metadata: dict

    vector_score: float = 0.0

    bm25_score: float = 0.0

    rerank_score: float = 0.0

    final_score: float = 0.0