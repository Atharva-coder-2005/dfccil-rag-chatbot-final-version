from utils.ingestion import IngestionPipeline
from rag_backend import RAGBackend


def main():

    pipeline = IngestionPipeline()

    documents = [

        {

            "pdf_path": "./uploaded_docs/DFCCIL_HR_Manual.pdf",

            "department": "HR"

        }

    ]

    print("=" * 60)
    print("Uploading PDF...")
    print("=" * 60)

    result = pipeline.ingest_documents(

        documents

    )

    print(result)

    rag = RAGBackend()

    print("\n" + "=" * 60)
    print("Retrieval Test")
    print("=" * 60)

    response = rag.retrieve(

        query="What is leave policy?",

        department="HR"

    )

    print("\nRetrieved Context\n")
    print(response["context"])


if __name__ == "__main__":

    main()