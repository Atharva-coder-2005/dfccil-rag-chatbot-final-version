from sentence_transformers import SentenceTransformer
from sentence_transformers import CrossEncoder

from utils.config import *

# -----------------------------------
# Singleton Models
# -----------------------------------

_embedding_model = None

_reranker_model = None


def get_embedding_model():

    global _embedding_model

    if _embedding_model is None:

        print("Loading Embedding Model...")

        _embedding_model = SentenceTransformer(

            str(EMBEDDING_MODEL_PATH)

        )

        print("Embedding Model Loaded")

    return _embedding_model


def get_reranker():

    global _reranker_model

    if _reranker_model is None:

        print("Loading Reranker...")

        _reranker_model = CrossEncoder(

            str(RERANK_MODEL_PATH)

        )

        print("Reranker Loaded")

    return _reranker_model


def create_embeddings(chunks):

    model = get_embedding_model()

    embeddings = model.encode(

        chunks,

        batch_size=BATCH_SIZE,

        normalize_embeddings=True,

        convert_to_numpy=True,

        show_progress_bar=True

    )

    return embeddings