from pathlib import Path

from nova.document_reader import DocumentReader


def print_result(name, result):
    print()
    print(name)
    print("=" * 40)

    print(f"Success: {result['success']}")
    print(f"Page count: {result['page_count']}")
    print(f"Needs fallback: {result['needs_fallback']}")
    print(f"Error: {result['error']}")

    print()

    if result["text"]:
        preview = result["text"][:500]
        print("Text preview:")
        print(preview)
    else:
        print("No extractable text found.")


def main():
    project_root = Path(__file__).resolve().parent.parent

    assignment_path = (
        project_root
        / "data"
        / "raw"
        / "courses"
        / "web-programming"
        / "assignments"
        / "Assignment_2_Responsive_Landing_Page (1).pdf"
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

    reader = DocumentReader()

    assignment_result = reader.read_pdf_text(assignment_path)
    lecture_result = reader.read_pdf_text(lecture_path)

    print_result(
        "Assignment 2",
        assignment_result
    )

    print_result(
        "Lecture 4 - Flexbox",
        lecture_result
    )


if __name__ == "__main__":
    main()