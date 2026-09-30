from nova.app_config import NOVA_DATABASE_PATH
from nova.course_manager import CourseManager
from nova.vector_store import VectorStore


def main():
    print("Nova AI")
    print("=" * 60)

    # --------------------------------
    # Load production database
    # --------------------------------

    vector_store = VectorStore(
        NOVA_DATABASE_PATH
    )

    # --------------------------------
    # Load configured courses
    # --------------------------------

    course_manager = CourseManager()

    active_courses = (
        course_manager
        .get_active_courses()
    )

    # --------------------------------
    # System information
    # --------------------------------

    print(
        f"Database: "
        f"{NOVA_DATABASE_PATH}"
    )

    print(
        f"Indexed chunks: "
        f"{vector_store.count_chunks()}"
    )

    print()

    print("Active courses:")

    if not active_courses:
        print(
            "- No active courses configured"
        )

    else:
        for course in active_courses:
            print(
                f"- {course['name']} "
                f"({course['short_name']})"
            )

    print()

    # --------------------------------
    # Application instructions
    # --------------------------------

    print(
        "Nova backend loaded successfully."
    )

    print()

    print(
        "To launch the Nova interface, run:"
    )

    print()

    print(
        "streamlit run src/app.py"
    )


if __name__ == "__main__":
    main()