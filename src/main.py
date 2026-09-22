from pathlib import Path

from nova.embedding_manager import EmbeddingManager
from nova.vector_store import VectorStore


def main():
    project_root = Path(__file__).resolve().parent.parent

    database_path = (
        project_root
        / "data"
        / "processed"
        / "nova_vectors.db"
    )

    embedding_manager = EmbeddingManager()
    vector_store = VectorStore(database_path)

    chunks = [
        {
            "chunk_id": "test-flexbox-1",
            "document_id": "web-lecture-04",
            "page_number": 3,
            "chunk_index": 1,
            "text": (
                "Flexbox is a one-dimensional layout system "
                "used to arrange items in a row or column."
            ),
        },
        {
            "chunk_id": "test-grid-1",
            "document_id": "web-lecture-05",
            "page_number": 2,
            "chunk_index": 1,
            "text": (
                "CSS Grid is a two-dimensional layout system "
                "that works with rows and columns."
            ),
        },
    ]

    embedded_chunks = embedding_manager.embed_chunks(
        chunks
    )

    save_result = vector_store.save_chunks(
        embedded_chunks
    )

    stored_chunks = vector_store.get_all_chunks()

    print("Nova AI - Vector Store Test")
    print("=" * 35)

    print(f"Saved: {save_result['saved']}")
    print(f"Failed: {save_result['failed']}")
    print(
        f"Chunks in database: "
        f"{vector_store.count_chunks()}"
    )

    print()

    for chunk in stored_chunks:
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Document: {chunk['document_id']}")
        print(f"Page: {chunk['page_number']}")
        print(
            f"Embedding dimensions: "
            f"{len(chunk['embedding'])}"
        )
        print("-" * 35)


if __name__ == "__main__":
    main()