from nova.app_config import (
    COURSES_ROOT,
    RENDERED_ROOT,
)
from nova.document_processor import DocumentProcessor


def main():
    print("Nova AI - Vision Progress Test")
    print("=" * 60)

    file_path = (
        COURSES_ROOT
        / "web-programming"
        / "lectures"
        / "04 - Layout with Flexbox.pdf"
    )

    rendered_directory = (
        RENDERED_ROOT
        / "progress-test"
    )

    processor = DocumentProcessor()

    result = processor.process_pdf(
        file_path=file_path,
        rendered_output_directory=(
            rendered_directory
        ),
        max_pages=1,
    )

    print("=" * 60)

    print(
        f"Success: "
        f"{result['success']}"
    )

    print(
        f"Method: "
        f"{result['method']}"
    )

    print(
        f"PDF page count: "
        f"{result['page_count']}"
    )

    print(
        f"Pages processed in test: "
        f"{len(result['pages'])}"
    )

    print(
        f"Error: "
        f"{result['error']}"
    )


if __name__ == "__main__":
    main()