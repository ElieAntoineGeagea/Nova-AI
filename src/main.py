from pathlib import Path

from nova.retrieval_manager import RetrievalManager
from nova.vector_store import VectorStore


def main():
    project_root = Path(__file__).resolve().parent.parent

    database_path = (
        project_root
        / "data"
        / "processed"
        / "nova_vectors.db"
    )

    vector_store = VectorStore(database_path)
    retrieval_manager = RetrievalManager()

    query = "How does Flexbox arrange elements?"

    result = retrieval_manager.search_store(
        query=query,
        vector_store=vector_store,
        top_k=2,
    )

    print("Nova AI - Stored Retrieval Test")
    print("=" * 40)

    print(f"Query: {query}")
    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")
    print()

    for position, item in enumerate(
        result["results"],
        start=1,
    ):
        print(f"Rank {position}")
        print(f"Chunk: {item['chunk_id']}")
        print(
            "Similarity:",
            round(
                item["similarity_score"],
                4,
            ),
        )
        print(f"Text: {item['text']}")
        print("-" * 40)


if __name__ == "__main__":
    main()