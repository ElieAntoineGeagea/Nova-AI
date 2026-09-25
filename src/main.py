from pathlib import Path

from nova.orchestrator import NovaOrchestrator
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

    orchestrator = NovaOrchestrator(
        vector_store
    )

    query = (
        "Make me 5 QCM questions "
        "about Assignment 2 "
        "in Web Programming."
    )

    result = orchestrator.handle(
        query=query
    )

    print("Nova AI - Orchestrator QCM Test")
    print("=" * 55)

    print(f"Request: {query}")
    print()

    print(
        f"Success: "
        f"{result['success']}"
    )

    print(
        f"Intent: "
        f"{result['intent']}"
    )

    print(
        f"Error: "
        f"{result['error']}"
    )

    print()

    intent_details = result.get(
        "intent_details"
    )

    if intent_details:
        print("Intent Routing:")

        print(
            f"Confidence: "
            f"{intent_details['confidence']}"
        )

        print(
            f"Reason: "
            f"{intent_details['reason']}"
        )

        print()

    agent_result = result.get(
        "result"
    )

    if agent_result:
        print(
            f"Course: "
            f"{agent_result['course_id']}"
        )

        print(
            f"Questions generated: "
            f"{len(agent_result['questions'])}"
        )

        print()

        if agent_result.get(
            "formatted_qcm"
        ):
            print("QCM:")
            print(
                agent_result[
                    "formatted_qcm"
                ]
            )

        print()
        print("Sources:")
        print("-" * 55)

        for source in agent_result.get(
            "sources",
            [],
        ):
            print(
                f"{source['source']} | "
                f"{source['document_id']} | "
                f"Page {source['page_number']} | "
                f"{source['chunk_id']}"
            )


if __name__ == "__main__":
    main()