from nova.course_manager import CourseManager
from nova.document_manager import DocumentManager


def main():
    course_manager = CourseManager()
    document_manager = DocumentManager()

    print("Nova AI - Active Courses")
    print("=" * 30)

    active_courses = course_manager.get_active_courses()

    for course in active_courses:
        print(f"- {course['name']} ({course['short_name']})")

    print()
    print(f"Total active courses: {len(active_courses)}")

    print()
    print("Web Programming Document Test")
    print("=" * 30)

    course = course_manager.find_course("Web")

    if course:
        files = document_manager.get_course_files(course["id"])

        print(f"Course: {course['name']}")
        print(f"Files found: {len(files)}")

        for file_path in files:
            relative_path = file_path.relative_to(
                document_manager.get_course_path(course["id"])
            )

            print(f"- {relative_path}")

    else:
        print("Web Programming course not found")


if __name__ == "__main__":
    main()