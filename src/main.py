from pathlib import Path

from nova.ingestion_manager import IngestionManager
from nova.vector_store import VectorStore


def main():
    project_root = Path(__file__).resolve().parent.parent

    assignment_path = (
        project_root
        / "data"
        / "raw"
        / "courses"
        / "web-programming"
        / "assignments"
        / "Assignment_2_Responsive_Landing_Page (1).pdf"
    )

    rendered_output = (
        project_root
        / "data"
        / "processed"
        / "web-programming"
        / "rendered"
        / "assignment-02-ingestion"
    )

    database_path = (
        project_root
        / "data"
        / "processed"
        / "nova_ingestion_test.db"
    )

    # Start this test with a clean database.
    if database_path.exists():
        database_path.unlink()

    vector_store = VectorStore(
        database_path
    )

    ingestion_manager = IngestionManager(
        vector_store
    )

    result = ingestion_manager.ingest_pdf(
        file_path=assignment_path,
        document_id="web-assignment-02",
        rendered_output_directory=rendered_output,
    )

    print("Nova AI - Full Ingestion Test")
    print("=" * 40)

    print(f"Success: {result['success']}")
    print(f"Method: {result['method']}")
    print(
        f"Chunks created: "
        f"{result['chunks_created']}"
    )
    print(
        f"Chunks embedded: "
        f"{result['chunks_embedded']}"
    )
    print(
        f"Chunks saved: "
        f"{result['chunks_saved']}"
    )
    print(
        f"Embedding failures: "
        f"{result['embedding_failures']}"
    )
    print(f"Error: {result['error']}")

    print()
    print(
        "Chunks currently in database:",
        vector_store.count_chunks(),
    )

    print()

    for chunk in vector_store.get_all_chunks():
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Page: {chunk['page_number']}")
        print(
            "Embedding dimensions:",
            len(chunk["embedding"]),
        )
        print("-" * 40)


if __name__ == "__main__":
    main()