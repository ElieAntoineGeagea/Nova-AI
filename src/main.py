from nova.app_config import NOVA_DATABASE_PATH
from nova.production_ingestion import ProductionIngestion
from nova.vector_store import VectorStore


def main():
    print("Nova AI - Production Ingestion Dry Run")
    print("=" * 60)

    vector_store = VectorStore(
        NOVA_DATABASE_PATH
    )

    production_ingestion = ProductionIngestion(
        vector_store
    )

    result = production_ingestion.ingest_all(
        dry_run=True
    )

    print(
        f"Success: "
        f"{result['success']}"
    )

    print(
        f"Documents found: "
        f"{result['documents_found']}"
    )

    print()

    print("Documents discovered:")
    print("-" * 60)

    for number, document in enumerate(
        result["documents"],
        start=1,
    ):
        print(
            f"{number}. "
            f"{document['document_id']}"
        )

        print(
            f"   Course: "
            f"{document['course_id']}"
        )

        print(
            f"   Type: "
            f"{document['document_type']}"
        )

        print(
            f"   File: "
            f"{document['file_path'].name}"
        )

        print()

    print("-" * 60)

    print(
        "No documents were processed "
        "because this was a dry run."
    )

    print(
        f"Chunks currently in nova.db: "
        f"{vector_store.count_chunks()}"
    )


if __name__ == "__main__":
    main()