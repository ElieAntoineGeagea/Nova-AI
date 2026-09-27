from nova.app_config import NOVA_DATABASE_PATH
from nova.production_ingestion import ProductionIngestion
from nova.vector_store import VectorStore


def main():
    print("Nova AI - Production Lecture Ingestion")
    print("=" * 60)

    vector_store = VectorStore(
        NOVA_DATABASE_PATH
    )

    production_ingestion = ProductionIngestion(
        vector_store
    )

    documents = (
        production_ingestion.discover_documents()
    )

    target_document_id = (
        "web-programming-lecture-04"
    )

    target_document = None

    for document in documents:
        if (
            document["document_id"]
            == target_document_id
        ):
            target_document = document
            break

    if target_document is None:
        print(
            "Lecture 4 was not found."
        )
        return

    print(
        f"Document: "
        f"{target_document['document_id']}"
    )

    print(
        f"File: "
        f"{target_document['file_path'].name}"
    )

    print(
        f"Chunks before ingestion: "
        f"{vector_store.count_chunks()}"
    )

    print()
    print(
        "Starting vision ingestion..."
    )
    print(
        "This may take several minutes."
    )
    print()

    result = (
        production_ingestion.ingest_document(
            target_document
        )
    )

    print()
    print("=" * 60)

    print(
        f"Success: "
        f"{result['success']}"
    )

    print(
        f"Method: "
        f"{result.get('method')}"
    )

    print(
        f"Pages: "
        f"{result.get('page_count')}"
    )

    print(
        f"Chunks created: "
        f"{result.get('chunks_created', 0)}"
    )

    print(
        f"Chunks saved: "
        f"{result.get('chunks_saved', 0)}"
    )

    print(
        f"Embedding failures: "
        f"{result.get('embedding_failures', 0)}"
    )

    print(
        f"Error: "
        f"{result.get('error')}"
    )

    print()

    print(
        f"Total chunks in nova.db: "
        f"{vector_store.count_chunks()}"
    )


if __name__ == "__main__":
    main()