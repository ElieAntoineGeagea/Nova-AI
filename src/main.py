from nova.app_config import NOVA_DATABASE_PATH
from nova.orchestrator import NovaOrchestrator
from nova.vector_store import VectorStore


def main():
    print("Nova AI - Production Orchestrator Test")
    print("=" * 60)

    vector_store = VectorStore(
        NOVA_DATABASE_PATH
    )

    print(
        f"Database: "
        f"{NOVA_DATABASE_PATH}"
    )

    print(
        f"Chunks in database: "
        f"{vector_store.count_chunks()}"
    )

    print()

    orchestrator = NovaOrchestrator(
        vector_store
    )

    query = (
        "What are the submission requirements "
        "for Assignment 2 in Web Programming?"
    )

    result = orchestrator.handle(
        query=query
    )

    print(f"Question: {query}")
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
            f"{agent_result.get('course_id')}"
        )

        print()

        if agent_result.get("answer"):
            print("Answer:")
            print(
                agent_result["answer"]
            )

        elif agent_result.get("response"):
            print("Response:")
            print(
                agent_result["response"]
            )

        print()

        print("Sources:")
        print("-" * 60)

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