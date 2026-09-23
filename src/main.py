from nova.course_router import CourseRouter


def test_question(
    router,
    question,
):
    result = router.route(
        question
    )

    print()
    print(f"Question: {question}")
    print(
        f"Success: "
        f"{result['success']}"
    )
    print(
        f"Course ID: "
        f"{result['course_id']}"
    )
    print(
        f"Confidence: "
        f"{result['confidence']}"
    )
    print(
        f"Reason: "
        f"{result['reason']}"
    )
    print(
        f"Error: "
        f"{result['error']}"
    )
    print("-" * 50)


def main():
    router = CourseRouter()

    print("Nova AI - Course Router Test")
    print("=" * 50)

    test_question(
        router,
        (
            "What do I need to submit "
            "for Assignment 2 in Web Programming?"
        ),
    )

    test_question(
        router,
        (
            "Explain linked lists and "
            "how to insert a node."
        ),
    )

    test_question(
        router,
        "Help me study for tomorrow.",
    )


if __name__ == "__main__":
    main()