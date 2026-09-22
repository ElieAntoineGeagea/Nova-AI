from pathlib import Path

from nova.retrieval_manager import RetrievalManager
from nova.vector_store import VectorStore


def main():
    project_root = Path(__file__).resolve().parent.parent

    database_path = (
        project_root
        / "data"
        / "processed"
        / "nova_ingestion_test.db"
    )

    vector_store = VectorStore(
        database_path
    )

    retrieval_manager = RetrievalManager()

    query = (
        "What do I need to submit "
        "for Assignment 2?"
    )

    result = retrieval_manager.search_store(
        query=query,
        vector_store=vector_store,
        top_k=3,
    )

    print("Nova AI - Real Document Retrieval")
    print("=" * 45)

    print(f"Query: {query}")
    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")
    print()

    for position, item in enumerate(
        result["results"],
        start=1,
    ):
        print(f"Rank {position}")
        print(f"Chunk ID: {item['chunk_id']}")
        print(f"Page: {item['page_number']}")

        print(
            "Similarity:",
            round(
                item["similarity_score"],
                4,
            ),
        )

        print()
        print(item["text"])
        print()
        print("-" * 45)


if __name__ == "__main__":
    main()