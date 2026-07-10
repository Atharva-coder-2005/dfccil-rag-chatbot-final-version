from utils.retrieval_pipeline import RetrievalPipeline


class RAGBackend:

    def __init__(self):

        self.retrieval = RetrievalPipeline()

    # ----------------------------------------------------
    # Retrieve Context
    # ----------------------------------------------------

    def retrieve(

        self,

        query,

        department=None,

        hybrid_top_k=50,

        rerank_top_k=10,

        adjacent_window=1

    ):

        return self.retrieval.retrieve(

            query=query,

            department=department,

            hybrid_top_k=hybrid_top_k,

            rerank_top_k=rerank_top_k,

            adjacent_window=adjacent_window

        )