from nova.app_config import NOVA_DATABASE_PATH
from nova.production_ingestion import ProductionIngestion
from nova.vector_store import VectorStore


def main():
    print("Nova AI - Duplicate Ingestion Protection Test")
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
        print("Lecture 4 was not found.")
        return

    print(
        f"Document: "
        f"{target_document['document_id']}"
    )

    print(
        f"Already indexed: "
        f"{target_document['already_indexed']}"
    )

    print(
        f"Existing chunks: "
        f"{vector_store.count_chunks_by_document(
            target_document_id
        )}"
    )

    print(
        f"Total chunks before: "
        f"{vector_store.count_chunks()}"
    )

    print()
    print("Attempting ingestion...")
    print()

    result = (
        production_ingestion.ingest_document(
            target_document
        )
    )

    print(
        f"Success: "
        f"{result['success']}"
    )

    print(
        f"Skipped: "
        f"{result.get('skipped')}"
    )

    print(
        f"Existing chunks: "
        f"{result.get('existing_chunks')}"
    )

    print(
        f"Chunks saved: "
        f"{result.get('chunks_saved', 0)}"
    )

    print(
        f"Error: "
        f"{result.get('error')}"
    )

    print()

    print(
        f"Total chunks after: "
        f"{vector_store.count_chunks()}"
    )


if __name__ == "__main__":
    main()