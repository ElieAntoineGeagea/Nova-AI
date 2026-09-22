from nova.embedding_manager import EmbeddingManager
from nova.retrieval_manager import RetrievalManager


def main():
    embedding_manager = EmbeddingManager()
    retrieval_manager = RetrievalManager()

    chunks = [
        {
            "chunk_id": "chunk-flexbox",
            "document_id": "web-lecture-04",
            "page_number": 3,
            "chunk_index": 1,
            "text": (
                "Flexbox is a one-dimensional layout system "
                "used to arrange items in a row or column."
            ),
        },
        {
            "chunk_id": "chunk-forms",
            "document_id": "web-lecture-02",
            "page_number": 8,
            "chunk_index": 1,
            "text": (
                "HTML forms are used to collect input "
                "and information from users."
            ),
        },
        {
            "chunk_id": "chunk-grid",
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

    query = "How does Flexbox arrange elements?"

    result = retrieval_manager.search(
        query=query,
        embedded_chunks=embedded_chunks,
        top_k=3,
    )

    print("Nova AI - Semantic Retrieval Test")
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