from nova.orchestrator import NovaOrchestrator
from nova.vector_store import VectorStore

from pathlib import Path


def test_intent(
    orchestrator,
    query,
):
    result = orchestrator.classify_intent(
        query
    )

    print()
    print(f"Request: {query}")
    print(f"Success: {result['success']}")
    print(f"Intent: {result['intent']}")
    print(
        f"Confidence: "
        f"{result['confidence']}"
    )
    print(f"Reason: {result['reason']}")
    print(f"Error: {result['error']}")
    print("-" * 55)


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

    print("Nova AI - Orchestrator Intent Test")
    print("=" * 55)

    test_intent(
        orchestrator,
        "What is Flexbox in Web Programming?",
    )

    test_intent(
        orchestrator,
        (
            "Help me solve Assignment 2 "
            "in Web Programming."
        ),
    )

    test_intent(
        orchestrator,
        (
            "Summarize Lecture 4 "
            "in Web Programming."
        ),
    )

    test_intent(
        orchestrator,
        (
            "Make me 20 QCM questions "
            "about CSS."
        ),
    )

    test_intent(
        orchestrator,
        (
            "Create a mock exam "
            "for DSA."
        ),
    )


if __name__ == "__main__":
    main()