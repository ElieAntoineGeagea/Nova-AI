from pathlib import Path

from nova.summarizer_agent import SummarizerAgent
from nova.vector_store import VectorStore


def main():
    project_root = (
        Path(__file__).resolve().parent.parent
    )

    database_path = (
        project_root
        / "data"
        / "processed"
        / "nova_course_test.db"
    )

    vector_store = VectorStore(
        database_path
    )

    summarizer_agent = SummarizerAgent(
        vector_store
    )

    query = (
        "Summarize Assignment 2 "
        "in Web Programming."
    )

    result = summarizer_agent.summarize(
        query=query
    )

    print("Nova AI - Summarizer Agent Test")
    print("=" * 55)

    print(f"Request: {query}")
    print()

    print(
        f"Success: "
        f"{result['success']}"
    )

    print(
        f"Course: "
        f"{result['course_id']}"
    )

    print(
        f"Document: "
        f"{result['document_id']}"
    )

    print(
        f"Error: "
        f"{result['error']}"
    )

    print()

    if result["summary"]:
        print("Summary:")
        print(result["summary"])
        print()

    print("Sources:")
    print("-" * 55)

    for source in result["sources"]:
        print(
            f"{source['source']} | "
            f"{source['document_id']} | "
            f"Page {source['page_number']} | "
            f"{source['chunk_id']}"
        )


if __name__ == "__main__":
    main()