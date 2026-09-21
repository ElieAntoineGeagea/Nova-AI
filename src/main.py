from pathlib import Path

from nova.document_processor import DocumentProcessor


def print_result(name, result):
    print()
    print(name)
    print("=" * 40)

    print(f"Success: {result['success']}")
    print(f"Method: {result['method']}")
    print(f"Page count: {result['page_count']}")
    print(f"Error: {result['error']}")

    print()

    for page in result["pages"]:
        print(f"Page {page['page_number']}")

        if result["method"] == "text":
            text = page.get("text", "")

            if text:
                print(text[:300])
            else:
                print("No text")

        elif result["method"] == "vision":
            print(page.get("data"))

        print("-" * 40)


def main():
    project_root = Path(__file__).resolve().parent.parent

    processor = DocumentProcessor()

    assignment_path = (
        project_root
        / "data"
        / "raw"
        / "courses"
        / "web-programming"
        / "assignments"
        / "Assignment_2_Responsive_Landing_Page (1).pdf"
    )

    assignment_output = (
        project_root
        / "data"
        / "processed"
        / "web-programming"
        / "rendered"
        / "assignment-02"
    )

    lecture_path = (
        project_root
        / "data"
        / "raw"
        / "courses"
        / "web-programming"
        / "lectures"
        / "04 - Layout with Flexbox.pdf"
    )

    lecture_output = (
        project_root
        / "data"
        / "processed"
        / "web-programming"
        / "rendered"
        / "lecture-04-test"
    )

    assignment_result = processor.process_pdf(
        assignment_path,
        assignment_output,
        max_pages=1,
    )

    lecture_result = processor.process_pdf(
        lecture_path,
        lecture_output,
        max_pages=1,
    )

    print_result(
        "Assignment 2 Test",
        assignment_result,
    )

    print_result(
        "Lecture 4 Test",
        lecture_result,
    )


if __name__ == "__main__":
    main()