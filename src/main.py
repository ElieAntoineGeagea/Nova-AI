from pathlib import Path

from nova.qcm_agent import QCMAgent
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

    qcm_agent = QCMAgent(
        vector_store
    )

    query = (
        "Make me 5 QCM questions "
        "about Assignment 2 "
        "in Web Programming."
    )

    result = qcm_agent.generate(
        query=query,
        top_k=8,
    )

    print("Nova AI - QCM Agent Test")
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
        f"Questions generated: "
        f"{len(result['questions'])}"
    )

    print(
        f"Error: "
        f"{result['error']}"
    )

    print()

    if result["formatted_qcm"]:
        print("QCM:")
        print(result["formatted_qcm"])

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