from nova.app_config import NOVA_DATABASE_PATH
from nova.production_ingestion import ProductionIngestion
from nova.vector_store import VectorStore


def main():
    print("Nova AI - Remaining Lecture Ingestion")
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
        "web-programming-lecture-01",
        "web-programming-lecture-02",
        "web-programming-lecture-03",
        "web-programming-lecture-05",
        "web-programming-lecture-06",
    }

    target_documents = [
        document
        for document in documents
        if document["document_id"]
        in target_document_ids
    ]

    target_documents.sort(
        key=lambda document: (
            document["document_id"]
        )
    )

    print(
        f"Lectures selected: "
        f"{len(target_documents)}"
    )

    print(
        f"Chunks before run: "
        f"{vector_store.count_chunks()}"
    )

    print()

    for document in target_documents:
        status = (
            "already indexed"
            if document[
                "already_indexed"
            ]
            else "pending"
        )

        print(
            f"{document['document_id']} "
            f"→ {status}"
        )

    print()
    print("=" * 60)

    completed = 0
    skipped = 0
    failed = 0
    chunks_saved = 0

    for number, document in enumerate(
        target_documents,
        start=1,
    ):
        print()
        print(
            f"LECTURE {number}/"
            f"{len(target_documents)}"
        )

        print("-" * 60)

        print(
            f"Document: "
            f"{document['document_id']}"
        )

        print(
            f"File: "
            f"{document['file_path'].name}"
        )

        print()

        result = (
            production_ingestion
            .ingest_document(
                document
            )
        )

        if result.get(
            "skipped",
            False,
        ):
            skipped += 1

            print(
                "Status: SKIPPED"
            )

            print(
                f"Existing chunks: "
                f"{result.get(
                    'existing_chunks',
                    0
                )}"
            )

            continue

        if result[
            "success"
        ]:
            completed += 1

            saved = result.get(
                "chunks_saved",
                0,
            )

            chunks_saved += saved

            print()
            print(
                "Status: COMPLETED"
            )

            print(
                f"Method: "
                f"{result.get('method')}"
            )

            print(
                f"Chunks created: "
                f"{result.get(
                    'chunks_created',
                    0
                )}"
            )

            print(
                f"Chunks saved: "
                f"{saved}"
            )

            print(
                f"Embedding failures: "
                f"{result.get(
                    'embedding_failures',
                    0
                )}"
            )

        else:
            failed += 1

            print()
            print(
                "Status: FAILED"
            )

            print(
                f"Error: "
                f"{result.get('error')}"
            )

        print()
        print(
            f"Current nova.db chunks: "
            f"{vector_store.count_chunks()}"
        )

        print("=" * 60)

    print()
    print("FINAL INGESTION SUMMARY")
    print("=" * 60)

    print(
        f"Lectures completed: "
        f"{completed}"
    )

    print(
        f"Lectures skipped: "
        f"{skipped}"
    )

    print(
        f"Lectures failed: "
        f"{failed}"
    )

    print(
        f"New chunks saved: "
        f"{chunks_saved}"
    )

    print(
        f"Total chunks in nova.db: "
        f"{vector_store.count_chunks()}"
    )


if __name__ == "__main__":
    main()