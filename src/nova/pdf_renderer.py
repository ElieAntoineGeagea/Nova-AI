from pathlib import Path

import pymupdf


class PDFRenderer:
    def render_pdf(self, file_path, output_directory, dpi=150):
        file_path = Path(file_path)
        output_directory = Path(output_directory)

        if not file_path.exists():
            return {
                "success": False,
                "images": [],
                "page_count": 0,
                "error": "File not found",
            }

        try:
            output_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            document = pymupdf.open(file_path)

            zoom = dpi / 72
            matrix = pymupdf.Matrix(zoom, zoom)

            images = []

            for page_number, page in enumerate(document):
                pixmap = page.get_pixmap(
                    matrix=matrix,
                    alpha=False
                )

                image_path = (
                    output_directory
                    / f"page_{page_number + 1:03}.png"
                )

                pixmap.save(image_path)

                images.append(image_path)

            document.close()

            return {
                "success": True,
                "images": images,
                "page_count": len(images),
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "images": [],
                "page_count": 0,
                "error": str(error),
            }