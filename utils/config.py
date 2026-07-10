from pathlib import Path

# ----------------------------
# Project Paths
# ----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_FOLDER = BASE_DIR / "uploaded_docs"

VECTOR_DB_PATH = BASE_DIR / "database" / "chroma_db"

MODEL_FOLDER = BASE_DIR / "models"

# ----------------------------
# Models
# ----------------------------

EMBEDDING_MODEL_PATH = MODEL_FOLDER / "bge-base-en-v1.5"

RERANK_MODEL_PATH = MODEL_FOLDER / "bge-reranker-base"

# ----------------------------
# ChromaDB
# ----------------------------

COLLECTION_NAME = "documents"

# ----------------------------
# Chunking
# ----------------------------

MAX_CHUNK_SIZE = 1200

MIN_CHUNK_SIZE = 300

OVERLAP_SENTENCES = 2

# ----------------------------
# Retrieval
# ----------------------------

VECTOR_TOP_K = 50

RERANK_TOP_K = 15

FINAL_TOP_K = 5

# ----------------------------
# Embedding
# ----------------------------

BATCH_SIZE = 32