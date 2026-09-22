from nova.embedding_manager import EmbeddingManager


def main():
    embedding_manager = EmbeddingManager()

    text = (
        "Flexbox is a one-dimensional layout system "
        "used to arrange items in a row or column."
    )

    result = embedding_manager.embed_text(text)

    print("Nova AI - Embedding Test")
    print("=" * 35)

    print(f"Success: {result['success']}")
    print(f"Dimensions: {result['dimensions']}")
    print(f"Error: {result['error']}")

    if result["embedding"]:
        print()
        print("First 10 embedding values:")
        print(result["embedding"][:10])


if __name__ == "__main__":
    main()