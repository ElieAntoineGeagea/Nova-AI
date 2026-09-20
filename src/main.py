from nova.course_manager import CourseManager
from nova.metadata_manager import MetadataManager
from nova.source_selector import SourceSelector


def main():
    course_manager = CourseManager()
    metadata_manager = MetadataManager()
    source_selector = SourceSelector(metadata_manager)

    course = course_manager.find_course("Web")

    if not course:
        print("Web Programming course not found")
        return

    course_id = course["id"]

    print("Nova AI - Source Selector Test")
    print("=" * 35)

    print()
    print("Assignment 2")
    print("-" * 35)

    assignment = source_selector.find_assignment(
        course_id,
        2
    )

    if assignment:
        print(f"Title: {assignment['title']}")
        print(f"File: {assignment['original_filename']}")
    else:
        print("Assignment not found")

    print()
    print("Lecture 4")
    print("-" * 35)

    lecture = source_selector.find_lecture(
        course_id,
        4
    )

    if lecture:
        print(f"Title: {lecture['title']}")
        print(f"File: {lecture['original_filename']}")
    else:
        print("Lecture not found")

    print()
    print("Search: flexbox")
    print("-" * 35)

    results = source_selector.search_sources(
        course_id,
        "flexbox"
    )

    for source in results:
        print(
            f"- {source['document_id']} "
            f"-> {source['title']}"
        )

    print()
    print(f"Total matching sources: {len(results)}")


if __name__ == "__main__":
    main()