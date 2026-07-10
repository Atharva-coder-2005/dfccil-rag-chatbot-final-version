import numpy as np

from utils.chroma_store import ChromaStore
from utils.embedding import get_embedding_model
from utils.search_result import SearchResult


class HybridRetriever:

    def __init__(

        self,

        bm25_manager

    ):

        self.store = ChromaStore()

        self.embedding_model = get_embedding_model()

        self.bm25 = bm25_manager

    # ----------------------------------------------------
    # Normalize Scores
    # ----------------------------------------------------

    def normalize(

    self,

    scores,

    reverse=False

):

        if len(scores) == 0:

            return []

        minimum = min(scores)

        maximum = max(scores)

        if maximum == minimum:

            return [1.0] * len(scores)

        normalized = [

            (score - minimum)

            /

            (maximum - minimum)

            for score in scores

        ]

        if reverse:

            normalized = [

                1.0 - score

                for score in normalized

            ]

        return normalized

    # ----------------------------------------------------
    # Hybrid Search
    # ----------------------------------------------------

    def search(

        self,

        query,

        department=None,

        vector_top_k=50,

        bm25_top_k=50

    ):

        # -----------------------------------------
        # Query Embedding
        # -----------------------------------------

        original_query = query

        query = (
            "Represent this sentence for searching relevant passages: "
            + original_query
        )

        embedding = self.embedding_model.encode(

            query,

            normalize_embeddings=True,

            convert_to_numpy=True

)

        # -----------------------------------------
        # Department Filter
        # -----------------------------------------

        where = None

        if department:

            where = {

                "department": department

            }

        # -----------------------------------------
        # Chroma Search
        # -----------------------------------------

        vector_results = self.store.search(

            query_embedding=embedding,

            top_k=vector_top_k,

            where=where

        )

        # -----------------------------------------
        # Convert To SearchResult
        # -----------------------------------------

        results = {}

        if not vector_results["ids"] or not vector_results["ids"][0]:
            return []
        
        ids = vector_results["ids"][0]

        texts = vector_results["documents"][0]

        metadatas = vector_results["metadatas"][0]

        distances = vector_results["distances"][0]

        normalized_vector = self.normalize(

            distances,reverse=True

        )

        for chunk_id, text, metadata, score in zip(

            ids,

            texts,

            metadatas,

            normalized_vector

        ):

            results[chunk_id] = SearchResult(

                chunk_id=chunk_id,

                text=text,

                metadata=metadata,

                vector_score=score

            )
        # -----------------------------------------
        # BM25 Search
        # -----------------------------------------

        bm25 = self.bm25.search(

            original_query,

            bm25_top_k

        )

        bm25_scores = [

            score

            for _, score in bm25

        ]

        normalized_bm25 = self.normalize(

            bm25_scores

        )

        # -----------------------------------------
        # BM25 UNION
        # -----------------------------------------

        bm25_ids = [

            chunk_id

            for chunk_id, _ in bm25

        ]

        missing_ids = [

            chunk_id

            for chunk_id in bm25_ids

            if chunk_id not in results

        ]

        if missing_ids:

            bm25_chunks = self.store.get_chunks_by_ids(

                missing_ids

            )

            ids_list = bm25_chunks["ids"]

            docs_list = bm25_chunks["documents"]

            metadata_list = bm25_chunks["metadatas"]

            for chunk_id, text, metadata in zip(

                ids_list,

                docs_list,

                metadata_list

            ):

                results[chunk_id] = SearchResult(

                    chunk_id=chunk_id,

                    text=text,

                    metadata=metadata

                        )
        for (

            chunk_id,

            _

        ), score in zip(

            bm25,

            normalized_bm25

        ):

            if chunk_id in results:

                results[chunk_id].bm25_score = score
        # -----------------------------------------
        # No Results
        # -----------------------------------------

        if not results:

            return []
        # -----------------------------------------
        # Hybrid Score
        # -----------------------------------------

        for result in results.values():

            result.final_score = (

                0.70 * result.vector_score

                +

                0.30 * result.bm25_score

            )

        ranked = sorted(

            results.values(),

            key=lambda x: x.final_score,

            reverse=True

        )
        return ranked[:50]