from pathlib import Path

from nova.pdf_renderer import PDFRenderer


def main():
    project_root = Path(__file__).resolve().parent.parent

    lecture_path = (
        project_root
        / "data"
        / "raw"
        / "courses"
        / "web-programming"
        / "lectures"
        / "04 - Layout with Flexbox.pdf"
    )

    output_directory = (
        project_root
        / "data"
        / "processed"
        / "web-programming"
        / "rendered"
        / "lecture-04"
    )

    renderer = PDFRenderer()

    result = renderer.render_pdf(
        lecture_path,
        output_directory
    )

    print("Nova AI - PDF Renderer Test")
    print("=" * 35)

    print(f"Success: {result['success']}")
    print(f"Page count: {result['page_count']}")
    print(f"Error: {result['error']}")

    print()

    if result["images"]:
        print("First rendered pages:")

        for image_path in result["images"][:5]:
            print(f"- {image_path}")

        print()

        print(f"Total rendered images: {len(result['images'])}")

    else:
        print("No images were created.")


if __name__ == "__main__":
    main()