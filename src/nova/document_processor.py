from pathlib import Path

from .document_reader import DocumentReader
from .pdf_renderer import PDFRenderer
from .vision_processor import VisionProcessor


class DocumentProcessor:
    def __init__(self):
        self.document_reader = (
            DocumentReader()
        )

        self.pdf_renderer = (
            PDFRenderer()
        )

        self.vision_processor = (
            VisionProcessor()
        )

    def process_pdf(
        self,
        file_path,
        rendered_output_directory,
        max_pages=None,
    ):
        file_path = Path(
            file_path
        )

        rendered_output_directory = Path(
            rendered_output_directory
        )

        # -----------------------------
        # Step 1: Try normal text extraction
        # -----------------------------

        text_result = (
            self.document_reader
            .read_pdf_text(
                file_path
            )
        )

        if not text_result[
            "success"
        ]:
            return {
                "success": False,
                "method": None,
                "pages": [],
                "page_count": 0,
                "error": (
                    text_result[
                        "error"
                    ]
                ),
            }

        # -----------------------------
        # Step 2: Use text if available
        # -----------------------------

        if not text_result[
            "needs_fallback"
        ]:
            pages = (
                text_result[
                    "pages"
                ]
            )

            if max_pages is not None:
                pages = pages[
                    :max_pages
                ]

            return {
                "success": True,
                "method": "text",
                "pages": pages,
                "page_count": (
                    text_result[
                        "page_count"
                    ]
                ),
                "error": None,
            }

        # -----------------------------
        # Step 3: Render image-based PDF
        # -----------------------------

        print(
            "Text layer unavailable."
        )

        print(
            "Rendering PDF pages..."
        )

        render_result = (
            self.pdf_renderer
            .render_pdf(
                file_path,
                rendered_output_directory,
            )
        )

        if not render_result[
            "success"
        ]:
            return {
                "success": False,
                "method": "vision",
                "pages": [],
                "page_count": 0,
                "error": (
                    render_result[
                        "error"
                    ]
                ),
            }

        images = (
            render_result[
                "images"
            ]
        )

        if max_pages is not None:
            images = images[
                :max_pages
            ]

        total_pages = len(
            images
        )

        print(
            f"Pages to process: "
            f"{total_pages}"
        )

        print()

        # -----------------------------
        # Step 4: Process each slide
        # -----------------------------

        processed_pages = []

        for page_number, image_path in enumerate(
            images,
            start=1,
        ):
            print(
                f"Processing page "
                f"{page_number}/"
                f"{total_pages}..."
            )

            vision_result = (
                self.vision_processor
                .analyze_slide(
                    image_path
                )
            )

            if vision_result[
                "success"
            ]:
                print(
                    f"Page {page_number} "
                    f"completed."
                )

            else:
                print(
                    f"Page {page_number} "
                    f"failed: "
                    f"{vision_result['error']}"
                )

            processed_pages.append(
                {
                    "page_number": (
                        page_number
                    ),
                    "image_path": str(
                        image_path
                    ),
                    "success": (
                        vision_result[
                            "success"
                        ]
                    ),
                    "data": (
                        vision_result[
                            "data"
                        ]
                    ),
                    "error": (
                        vision_result[
                            "error"
                        ]
                    ),
                }
            )

            print()

        print(
            "Vision processing complete."
        )

        # -----------------------------
        # Step 5: Return processed pages
        # -----------------------------

        return {
            "success": True,
            "method": "vision",
            "pages": (
                processed_pages
            ),
            "page_count": (
                render_result[
                    "page_count"
                ]
            ),
            "error": None,
        }