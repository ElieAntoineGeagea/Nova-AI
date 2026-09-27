from nova.app_config import NOVA_DATABASE_PATH
from nova.production_ingestion import ProductionIngestion
from nova.vector_store import VectorStore


def main():
    print("Nova AI - First Production Ingestion")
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

    target_document_ids = {
        "web-programming-assignment-01",
        "web-programming-assignment-02",
        "web-programming-syllabus",
    }

    target_documents = [
        document
        for document in documents
        if document["document_id"]
        in target_document_ids
    ]

    print(
        f"Documents selected: "
        f"{len(target_documents)}"
    )

    print()

    total_chunks_saved = 0
    successful_documents = 0
    failed_documents = 0

    for document in target_documents:
        print(
            f"Ingesting: "
            f"{document['document_id']}"
        )

        result = (
            production_ingestion.ingest_document(
                document
            )
        )

        print(
            f"Success: "
            f"{result['success']}"
        )

        print(
            f"Method: "
            f"{result.get('method')}"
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
            f"Error: "
            f"{result.get('error')}"
        )

        print("-" * 60)

        if result["success"]:
            successful_documents += 1

            total_chunks_saved += (
                result.get(
                    "chunks_saved",
                    0,
                )
            )

        else:
            failed_documents += 1

    print()
    print("Production ingestion summary")
    print("=" * 60)

    print(
        f"Successful documents: "
        f"{successful_documents}"
    )

    print(
        f"Failed documents: "
        f"{failed_documents}"
    )

    print(
        f"Chunks saved this run: "
        f"{total_chunks_saved}"
    )

    print(
        f"Total chunks in nova.db: "
        f"{vector_store.count_chunks()}"
    )


if __name__ == "__main__":
    main()