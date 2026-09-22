from pathlib import Path

from nova.answer_generator import AnswerGenerator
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
    answer_generator = AnswerGenerator()

    query = (
        "What do I need to submit "
        "for Assignment 2?"
    )

    retrieval_result = retrieval_manager.search_store(
        query=query,
        vector_store=vector_store,
        top_k=3,
    )

    if not retrieval_result["success"]:
        print("Retrieval failed")
        print(retrieval_result["error"])
        return

    answer_result = answer_generator.generate_answer(
        query=query,
        retrieved_chunks=retrieval_result["results"],
    )

    print("Nova AI - Grounded Answer Test")
    print("=" * 45)

    print(f"Question: {query}")
    print()

    print(f"Success: {answer_result['success']}")
    print(f"Error: {answer_result['error']}")
    print()

    print("Answer:")
    print(answer_result["answer"])

    print()
    print("Sources:")
    print("-" * 45)

    for source in answer_result["sources"]:
        print(
            f"{source['source']} | "
            f"{source['document_id']} | "
            f"Page {source['page_number']} | "
            f"{source['chunk_id']}"
        )


if __name__ == "__main__":
    main()