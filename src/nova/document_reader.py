from pathlib import Path

from pypdf import PdfReader


class DocumentReader:
    def read_pdf_text(self, file_path):
        file_path = Path(file_path)

        if not file_path.exists():
            return {
                "success": False,
                "text": "",
                "page_count": 0,
                "needs_fallback": False,
                "error": "File not found",
            }

        try:
            reader = PdfReader(file_path)

            pages_text = []

            for page in reader.pages:
                text = page.extract_text()

                if text:
                    pages_text.append(text.strip())

            full_text = "\n\n".join(pages_text).strip()

            needs_fallback = len(full_text) == 0

            return {
                "success": True,
                "text": full_text,
                "page_count": len(reader.pages),
                "needs_fallback": needs_fallback,
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "text": "",
                "page_count": 0,
                "needs_fallback": False,
                "error": str(error),
            }