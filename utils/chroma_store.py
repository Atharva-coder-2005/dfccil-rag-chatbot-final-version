from chromadb import PersistentClient

from utils.config import *


class ChromaStore:

    def __init__(self):

        self.client = PersistentClient(

            path=str(VECTOR_DB_PATH)

        )

        self.collection = self.client.get_or_create_collection(

            name=COLLECTION_NAME

        )

    # ----------------------------------------------------
    # Total Chunks
    # ----------------------------------------------------

    def count(self):

        return self.collection.count()

    # ----------------------------------------------------
    # Insert Chunks
    # ----------------------------------------------------

    def add_chunks(

        self,

        ids,

        embeddings,

        documents,

        metadatas

    ):

        self.collection.add(

            ids=ids,

            embeddings=embeddings.tolist(),

            documents=documents,

            metadatas=metadatas

        )

    # ----------------------------------------------------
    # Vector Search
    # ----------------------------------------------------

    def search(

        self,

        query_embedding,

        top_k,

        where=None

    ):

        return self.collection.query(

            query_embeddings=[

                query_embedding.tolist()

            ],

            n_results=top_k,

            where=where,

            include=[

                "documents",

                "metadatas",

                "distances"

            ]

        )

    # ----------------------------------------------------
    # Delete By Document ID
    # ----------------------------------------------------

    def delete_document(

        self,

        document_id

    ):

        self.collection.delete(

            where={

                "document_id": document_id

            }

        )

    # ----------------------------------------------------
    # Duplicate Check
    # ----------------------------------------------------

    def document_exists(

        self,

        file_hash

    ):

        result = self.collection.get(

            where={

                "file_hash": file_hash

            },

            limit=1

        )

        return len(result["ids"]) > 0

    # ----------------------------------------------------
    # Get Chunks
    # ----------------------------------------------------

    def get_chunks(

        self,

        where=None,

        ids=None

    ):

        return self.collection.get(

            where=where,

            ids=ids

        )

    # ----------------------------------------------------
    # Get Single Chunk
    # ----------------------------------------------------

    def get_chunk_by_id(

        self,

        chunk_id

    ):

        result = self.collection.get(

            ids=[chunk_id]

        )

        if len(result["ids"]) == 0:

            return None

        return result

    # ----------------------------------------------------
    # Collection Info
    # ----------------------------------------------------

    def collection_info(self):

        return {

            "collection":

                COLLECTION_NAME,

            "total_chunks":

                self.count()

        }
    # ----------------------------------------------------
    # Get Chunks By IDs
    # ----------------------------------------------------

    def get_chunks_by_ids(

        self,

        ids

    ):

        return self.collection.get(

            ids=ids,

            include=[

                "documents",

                "metadatas"

            ]

        )
    
    # ----------------------------------------------------
    # Get Document Chunks
    # ----------------------------------------------------

    def get_document_chunks(

        self,

        document_id

    ):

        result = self.collection.get(

            where={

                "document_id": document_id

            },

            include=[

                "documents",

                "metadatas"

            ]

        )

        return result