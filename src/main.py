from nova.course_manager import CourseManager
from nova.document_manager import DocumentManager
from nova.metadata_manager import MetadataManager


def main():
    course_manager = CourseManager()
    document_manager = DocumentManager()
    metadata_manager = MetadataManager()

    print("Nova AI - Web Programming Test")
    print("=" * 35)

    course = course_manager.find_course("Web")

    if not course:
        print("Web Programming course not found")
        return

    course_id = course["id"]

    print(f"Course: {course['name']}")
    print()

    files = document_manager.get_course_files(course_id)

    print(f"Raw files found: {len(files)}")

    sources = metadata_manager.get_sources(course_id)

    print(f"Metadata source records: {len(sources)}")

    profile = metadata_manager.load_course_profile(course_id)

    if profile:
        print()
        print("Course Profile")
        print("=" * 35)

        print(f"Professor: {profile.get('professor')}")
        print(f"Language: {profile.get('language')}")
        print(f"Total pages: {profile.get('total_pages')}")
        print(f"Source count: {profile.get('source_count')}")

        scope = profile.get("current_material_scope", {})

        print(f"Lectures available: {scope.get('lecture_count')}")
        print(f"Assignments available: {scope.get('assignment_count')}")
        print(f"Syllabi available: {scope.get('syllabus_count')}")

    else:
        print("No processed course profile found")


if __name__ == "__main__":
    main()