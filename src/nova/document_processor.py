from pathlib import Path

from .document_reader import DocumentReader
from .pdf_renderer import PDFRenderer
from .vision_processor import VisionProcessor


class DocumentProcessor:
    def __init__(self):
        self.document_reader = DocumentReader()
        self.pdf_renderer = PDFRenderer()
        self.vision_processor = VisionProcessor()

    def process_pdf(
        self,
        file_path,
        rendered_output_directory,
        max_pages=None,
    ):
        file_path = Path(file_path)
        rendered_output_directory = Path(
            rendered_output_directory
        )

        text_result = self.document_reader.read_pdf_text(
            file_path
        )

        if not text_result["success"]:
            return {
                "success": False,
                "method": None,
                "pages": [],
                "page_count": 0,
                "error": text_result["error"],
            }

        if not text_result["needs_fallback"]:
            pages = text_result["pages"]

            if max_pages is not None:
                pages = pages[:max_pages]

            return {
                "success": True,
                "method": "text",
                "pages": pages,
                "page_count": text_result["page_count"],
                "error": None,
            }

        render_result = self.pdf_renderer.render_pdf(
            file_path,
            rendered_output_directory,
        )

        if not render_result["success"]:
            return {
                "success": False,
                "method": "vision",
                "pages": [],
                "page_count": 0,
                "error": render_result["error"],
            }

        images = render_result["images"]

        if max_pages is not None:
            images = images[:max_pages]

        processed_pages = []

        for page_number, image_path in enumerate(
            images,
            start=1,
        ):
            vision_result = (
                self.vision_processor.analyze_slide(
                    image_path
                )
            )

            processed_pages.append(
                {
                    "page_number": page_number,
                    "image_path": str(image_path),
                    "success": vision_result["success"],
                    "data": vision_result["data"],
                    "error": vision_result["error"],
                }
            )

        return {
            "success": True,
            "method": "vision",
            "pages": processed_pages,
            "page_count": render_result["page_count"],
            "error": None,
        }