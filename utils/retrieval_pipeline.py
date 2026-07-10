from collections import defaultdict
from copy import deepcopy
from utils.hybrid_retriever import HybridRetriever
from utils.reranker import Reranker
from utils.bm25_manager import BM25Manager
from utils.chroma_store import ChromaStore
from utils.search_result import SearchResult

class RetrievalPipeline:

    def __init__(

        self

    ):
        self.store = ChromaStore()

        self.bm25 = BM25Manager()

        self.hybrid = HybridRetriever(

            self.bm25

        )

        self.reranker = Reranker()

    # ----------------------------------------------------
    # Remove Duplicate Chunks
    # ----------------------------------------------------

    def remove_duplicates(

        self,

        results

    ):

        unique = []

        seen = set()

        for result in results:

            if result.chunk_id in seen:

                continue

            seen.add(

                result.chunk_id

            )

            unique.append(

                result

            )

        return unique

    
    # ----------------------------------------------------
    # Expand Adjacent Chunks
    # ----------------------------------------------------

    def expand_adjacent_chunks(

        self,

        results,

        window=1

    ):

        expanded = []

        document_cache = {}

        for result in results:

            document_id = result.metadata[

                "document_id"

            ]

            if document_id not in document_cache:

                fetched = self.store.get_document_chunks(

                    document_id

                )
                if not fetched["ids"]:

                    continue

                ids = fetched["ids"]

                texts = fetched["documents"]

                metadatas = fetched["metadatas"]

                chunk_map = {}

                print("\n===== DOCUMENT CHUNKS =====")

                for i, (chunk_id, text, metadata) in enumerate(

                    zip(ids, texts, metadatas)

                ):

                    if i == 20:

                        break

                    print(

                        metadata["chunk_index"],

                        metadata["page"],

                        chunk_id

                    )

                for chunk_id, text, metadata in zip(

                    ids,

                    texts,

                    metadatas

                ):

                    chunk_map[

                        metadata["chunk_index"]

                    ] = SearchResult(

                        chunk_id=chunk_id,

                        text=text,

                        metadata=metadata

                    )

                document_cache[

                    document_id

                ] = chunk_map

            chunk_map = document_cache[

                document_id

            ]

            current_index = result.metadata[

                "chunk_index"

            ]

            for index in range(

                current_index - window,

                current_index + window + 1

            ):

                if index in chunk_map:
                    adjacent = deepcopy(

                    chunk_map[index]

                )
                    if adjacent.chunk_id == result.chunk_id:

                        adjacent.vector_score = result.vector_score

                        adjacent.bm25_score = result.bm25_score

                        adjacent.rerank_score = result.rerank_score

                        adjacent.final_score = result.final_score

                    expanded.append(

                        adjacent

                    )

        expanded = self.remove_duplicates(

            expanded

        )

        return expanded

    # ----------------------------------------------------
    # Build Final Context
    # ----------------------------------------------------

    def build_context(

        self,

        results

    ):

        grouped = defaultdict(

            list

        )

        for result in results:

            document_id = result.metadata[

                "document_id"

            ]

            grouped[

                document_id

            ].append(

                result

            )

        context = []

        for chunks in grouped.values():

            chunks.sort(

                key=lambda x:

                x.metadata["chunk_index"]

            )

            for chunk in chunks:

                context.append(

                    f"[Source: {chunk.metadata['source_file']} | "
                    f"Page: {chunk.metadata['page']}]\n"
                    f"{chunk.text}"

                )

        return "\n\n".join(

            context

        )
        # ----------------------------------------------------
    # Retrieve
    # ----------------------------------------------------

    def retrieve(

        self,

        query,

        department=None,

        hybrid_top_k=50,

        rerank_top_k=10,

        adjacent_window=1

    ):

        # -----------------------------------------
        # Hybrid Retrieval
        # -----------------------------------------

        hybrid_results = self.hybrid.search(

            query=query,

            department=department,

            vector_top_k=hybrid_top_k,

            bm25_top_k=hybrid_top_k

        )

        if not hybrid_results:

            return {

                "query": query,

                "context": "",

                "results": []

            }

        # -----------------------------------------
        # Re-rank
        # -----------------------------------------

        reranked = hybrid_results[:10]
            
        if not reranked:

            return {

                "query": query,

                "context": "",

                "results": []

            }

        # -----------------------------------------
        # Expand Adjacent Chunks
        # -----------------------------------------

        expanded = self.expand_adjacent_chunks(

            reranked,

            window=adjacent_window

        )
        # -----------------------------------------
        # Remove Duplicates
        # -----------------------------------------

        expanded = self.remove_duplicates(

            expanded

        )

        # -----------------------------------------
        # Build Context
        # -----------------------------------------

        context = self.build_context(

            expanded

        )

        return {

            "query": query,

            "context": context,

            "results": expanded

        }