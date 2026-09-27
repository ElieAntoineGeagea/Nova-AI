from pathlib import Path

from nova.mock_exam_agent import MockExamAgent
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

    mock_exam_agent = MockExamAgent(
        vector_store
    )

    query = (
        "Create a mock exam "
        "for Web Programming."
    )

    result = mock_exam_agent.generate(
        query=query
    )

    print("Nova AI - Mock Exam Agent Test")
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
        f"Error: "
        f"{result['error']}"
    )

    print()

    if result["exam"]:
        print("Mock Exam:")
        print(result["exam"])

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