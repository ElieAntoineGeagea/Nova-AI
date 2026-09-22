from pathlib import Path

from nova.chunk_manager import ChunkManager
from nova.document_reader import DocumentReader
from nova.vision_processor import VisionProcessor


def print_chunks(name, chunks):
    print()
    print(name)
    print("=" * 45)

    print(f"Chunks created: {len(chunks)}")
    print()

    for chunk in chunks:
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Page: {chunk['page_number']}")
        print(f"Chunk index: {chunk['chunk_index']}")
        print()
        print(chunk["text"])
        print("-" * 45)


def main():
    project_root = Path(__file__).resolve().parent.parent

    chunk_manager = ChunkManager()
    document_reader = DocumentReader()
    vision_processor = VisionProcessor()

    # -----------------------------
    # Test 1: Text-based PDF
    # -----------------------------

    assignment_path = (
        project_root
        / "data"
        / "raw"
        / "courses"
        / "web-programming"
        / "assignments"
        / "Assignment_2_Responsive_Landing_Page (1).pdf"
    )

    assignment_result = document_reader.read_pdf_text(
        assignment_path
    )

    assignment_chunks = chunk_manager.chunk_pages(
        pages=assignment_result["pages"],
        document_id="web-assignment-02",
    )

    print_chunks(
        "Assignment 2 Chunks",
        assignment_chunks,
    )

    # -----------------------------
    # Test 2: Vision-based slide
    # -----------------------------

    slide_path = (
        project_root
        / "data"
        / "processed"
        / "web-programming"
        / "rendered"
        / "lecture-04"
        / "page_003.png"
    )

    vision_result = vision_processor.analyze_slide(
        slide_path
    )

    vision_page = {
        "page_number": 3,
        "data": vision_result["data"],
    }

    lecture_chunks = chunk_manager.chunk_pages(
        pages=[vision_page],
        document_id="web-lecture-04",
    )

    print_chunks(
        "Lecture 4 Page 3 Chunks",
        lecture_chunks,
    )


if __name__ == "__main__":
    main()