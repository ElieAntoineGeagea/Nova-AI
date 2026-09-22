from pathlib import Path

from nova.ingestion_manager import IngestionManager
from nova.retrieval_manager import RetrievalManager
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
        / "assignment-02-course-test"
    )

    database_path = (
        project_root
        / "data"
        / "processed"
        / "nova_course_test.db"
    )

    # Start with a clean test database.
    if database_path.exists():
        database_path.unlink()

    vector_store = VectorStore(database_path)

    ingestion_manager = IngestionManager(
        vector_store
    )

    retrieval_manager = RetrievalManager()

    # -----------------------------
    # Ingest Assignment 2
    # -----------------------------

    ingestion_result = ingestion_manager.ingest_pdf(
        file_path=assignment_path,
        document_id="web-assignment-02",
        rendered_output_directory=rendered_output,
        course_id="web-programming",
    )

    print("Nova AI - Course-Aware Test")
    print("=" * 45)

    print("Ingestion:")
    print(
        f"Success: "
        f"{ingestion_result['success']}"
    )
    print(
        f"Chunks saved: "
        f"{ingestion_result['chunks_saved']}"
    )

    print()

    # -----------------------------
    # Check stored course IDs
    # -----------------------------

    web_chunks = (
        vector_store.get_chunks_by_course(
            "web-programming"
        )
    )

    print(
        "Web Programming chunks:",
        len(web_chunks),
    )

    for chunk in web_chunks:
        print(
            chunk["chunk_id"],
            "->",
            chunk["course_id"],
        )

    print()

    # -----------------------------
    # Search Web Programming
    # -----------------------------

    query = (
        "What do I need to submit "
        "for Assignment 2?"
    )

    result = retrieval_manager.search_store(
        query=query,
        vector_store=vector_store,
        course_id="web-programming",
        top_k=3,
    )

    print("Course-filtered retrieval:")
    print(f"Query: {query}")
    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")
    print()

    for position, item in enumerate(
        result["results"],
        start=1,
    ):
        print(f"Rank {position}")
        print(
            f"Course: "
            f"{item['course_id']}"
        )
        print(
            f"Chunk: "
            f"{item['chunk_id']}"
        )
        print(
            "Similarity:",
            round(
                item["similarity_score"],
                4,
            ),
        )
        print("-" * 45)

    # -----------------------------
    # Test wrong course
    # -----------------------------

    wrong_course_result = (
        retrieval_manager.search_store(
            query=query,
            vector_store=vector_store,
            course_id="nlp",
            top_k=3,
        )
    )

    print()
    print("Wrong-course test:")
    print(
        f"Success: "
        f"{wrong_course_result['success']}"
    )
    print(
        f"Error: "
        f"{wrong_course_result['error']}"
    )


if __name__ == "__main__":
    main()