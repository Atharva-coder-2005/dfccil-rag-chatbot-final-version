from utils.embedding import get_reranker
import numpy as np

class Reranker:

    def __init__(self):

        self.model = get_reranker()

    def rerank(

        self,

        query,

        candidates,

        top_k=5

    ):

        if not candidates:

            return []

        sentence_pairs = [

            (

                query,

                candidate.text

            )

            for candidate in candidates

        ]

        scores = self.model.predict(

            sentence_pairs

        )

        for candidate, score in zip(

            candidates,

            scores

        ):

            candidate.rerank_score = float(score)

            if np.isnan(candidate.rerank_score):

                candidate.rerank_score = -1e9

        candidates.sort(

            key=lambda x: x.rerank_score,

            reverse=True

        )

        return candidates[:top_k]