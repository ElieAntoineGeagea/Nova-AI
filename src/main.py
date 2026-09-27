from nova.app_config import NOVA_DATABASE_PATH
from nova.vector_store import VectorStore


def main():
    print("Nova AI - Main Database Setup")
    print("=" * 50)

    print(
        f"Database path: "
        f"{NOVA_DATABASE_PATH}"
    )

    vector_store = VectorStore(
        NOVA_DATABASE_PATH
    )

    chunk_count = (
        vector_store.count_chunks()
    )

    print()
    print("Database initialized successfully.")
    print(
        f"Chunks currently stored: "
        f"{chunk_count}"
    )

    print()
    print(
        "Nova AI permanent database is ready."
    )


if __name__ == "__main__":
    main()