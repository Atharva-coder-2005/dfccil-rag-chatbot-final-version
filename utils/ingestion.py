from utils.pdf_loader import PDFLoader
from utils.chunking import Chunker
from utils.metadata import MetadataManager
from utils.embedding import create_embeddings
from utils.chroma_store import ChromaStore
from utils.bm25_manager import BM25Manager


class IngestionPipeline:

    def __init__(self):

        self.chunker = Chunker()

        self.metadata = MetadataManager()

        self.store = ChromaStore()

        self.bm25 = BM25Manager()

    # ----------------------------------------------------
    # Process Single PDF
    # ----------------------------------------------------

    def _process_single_pdf(

        self,

        pdf_path,

        department

    ):

        loader = PDFLoader(

            pdf_path

        )

        try:

            file_hash = loader.get_file_hash()

            # -----------------------------------------
            # Duplicate Check
            # -----------------------------------------

            if self.store.document_exists(

                file_hash

            ):

                return {

                    "status": "duplicate",

                    "file": loader.pdf_path.name,

                    "message": "Document already exists."

                }

            document_id = self.metadata.generate_document_id()

            chunk_ids = []

            documents = []

            metadatas = []
            global_chunk_index=0
            # -----------------------------------------
            # Page Wise Processing
            # -----------------------------------------

            for page in loader.extract_pages():

                chunks = self.chunker.create_chunks(

                    page["text"]

                )

                for chunk in chunks:
                    chunk.chunk_index = global_chunk_index
                    global_chunk_index += 1
                    chunk_id = self.metadata.generate_chunk_id()

                    chunk_ids.append(

                        chunk_id

                    )

                    documents.append(

                        chunk.text

                    )

                    metadatas.append(

                        self.metadata.build_metadata(

                            document_id=document_id,

                            chunk_id=chunk_id,

                            file_hash=file_hash,

                            department=department,

                            source_file=page["source_file"],

                            page=page["page"],

                            chunk=chunk

                        )

                    )

            # -----------------------------------------
            # No Readable Text
            # -----------------------------------------

            if not documents:

                return {

                    "status": "failed",

                    "file": loader.pdf_path.name,

                    "message": "No readable text found."

                }

            # -----------------------------------------
            # Sanity Check
            # -----------------------------------------

            assert (

                len(chunk_ids)

                ==

                len(documents)

                ==

                len(metadatas)

            ), "Chunk generation mismatch."

            # -----------------------------------------
            # Embeddings
            # -----------------------------------------

            embeddings = create_embeddings(

                documents

            )

            # -----------------------------------------
            # Store In Chroma
            # -----------------------------------------

            self.store.add_chunks(

                ids=chunk_ids,

                embeddings=embeddings,

                documents=documents,

                metadatas=metadatas

            )

            # -----------------------------------------
            # Update BM25
            # -----------------------------------------

            self.bm25.add_documents(

                ids=chunk_ids,

                documents=documents

            )

            return {

                "status": "success",

                "file": loader.pdf_path.name,

                "document_id": document_id,

                "chunks": len(documents)

            }

        except Exception as e:

            return {

                "status": "failed",

                "file": loader.pdf_path.name,

                "message": str(e)

            }

    # ----------------------------------------------------
    # Public API
    # ----------------------------------------------------

    def ingest_documents(

        self,

        documents

    ):

        """
        documents = [

            {

                "pdf_path": "...",

                "department": "HR"

            },

            {

                "pdf_path": "...",

                "department": "Finance"

            }

        ]
        """

        results = []

        for document in documents:

            result = self._process_single_pdf(

                pdf_path=document["pdf_path"],

                department=document["department"]

            )

            results.append(

                result

            )

        return results