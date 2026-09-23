from pathlib import Path

from nova.rag_service import RAGService
from nova.vector_store import VectorStore


def main():
    project_root = Path(__file__).resolve().parent.parent

    database_path = (
        project_root
        / "data"
        / "processed"
        / "nova_course_test.db"
    )

    vector_store = VectorStore(
        database_path
    )

    rag_service = RAGService(
        vector_store
    )

    query = (
        "What do I need to submit for "
        "Assignment 2 in Web Programming?"
    )

    result = rag_service.ask(
        query=query,
        top_k=3,
    )

    print("Nova AI - RAG Service Test")
    print("=" * 45)

    print(f"Question: {query}")
    print()
    print(f"Success: {result['success']}")
    print(f"Course: {result['course_id']}")
    print(f"Error: {result['error']}")
    print()

    if result["routing"]:
        print("Routing:")
        print(
            f"Confidence: "
            f"{result['routing']['confidence']}"
        )
        print(
            f"Reason: "
            f"{result['routing']['reason']}"
        )
        print()

    if result["answer"]:
        print("Answer:")
        print(result["answer"])
        print()

    print("Sources:")
    print("-" * 45)

    for source in result["sources"]:
        print(
            f"{source['source']} | "
            f"{source['document_id']} | "
            f"Page {source['page_number']} | "
            f"{source['chunk_id']}"
        )


if __name__ == "__main__":
    main()