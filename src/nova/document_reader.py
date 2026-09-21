from pathlib import Path

from pypdf import PdfReader


class DocumentReader:
    def read_pdf_text(self, file_path):
        file_path = Path(file_path)

        if not file_path.exists():
            return {
                "success": False,
                "text": "",
                "pages": [],
                "page_count": 0,
                "needs_fallback": False,
                "error": "File not found",
            }

        try:
            reader = PdfReader(file_path)

            pages = []
            full_text_parts = []

            for page_number, page in enumerate(
                reader.pages,
                start=1
            ):
                text = page.extract_text()

                if text:
                    text = text.strip()
                else:
                    text = ""

                pages.append(
                    {
                        "page_number": page_number,
                        "text": text,
                    }
                )

                if text:
                    full_text_parts.append(text)

            full_text = "\n\n".join(
                full_text_parts
            ).strip()

            needs_fallback = len(full_text) == 0

            return {
                "success": True,
                "text": full_text,
                "pages": pages,
                "page_count": len(reader.pages),
                "needs_fallback": needs_fallback,
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "text": "",
                "pages": [],
                "page_count": 0,
                "needs_fallback": False,
                "error": str(error),
            }