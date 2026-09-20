from nova.course_manager import CourseManager


def main():
    manager = CourseManager()

    print("Nova AI - Active Courses")
    print("=" * 30)

    active_courses = manager.get_active_courses()

    for course in active_courses:
        print(f"- {course['name']} ({course['short_name']})")

    print()
    print(f"Total active courses: {len(active_courses)}")

    print()
    print("Course Search Test")
    print("=" * 30)

    test_queries = [
        "NLP",
        "Web",
        "nosql",
        "AI",
        "analyse-de-projet",
    ]

    for query in test_queries:
        course = manager.find_course(query)

        if course:
            print(f"{query} -> {course['name']}")
        else:
            print(f"{query} -> Course not found")


if __name__ == "__main__":
    main()