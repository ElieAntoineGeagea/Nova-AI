from pathlib import Path

from nova.vision_processor import VisionProcessor


def main():
    project_root = Path(__file__).resolve().parent.parent

    image_path = (
        project_root
        / "data"
        / "processed"
        / "web-programming"
        / "rendered"
        / "lecture-04"
        / "page_003.png"
    )

    processor = VisionProcessor()

    result = processor.analyze_slide(image_path)

    print("Nova AI - Vision Processor Test")
    print("=" * 35)

    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")

    print()

    if result["data"]:
        print("Structured extraction:")
        print(result["data"])
    else:
        print("No structured data returned.")


if __name__ == "__main__":
    main()