class ChunkManager:
    def __init__(
        self,
        max_characters=1200,
        overlap_characters=200,
    ):
        self.max_characters = max_characters
        self.overlap_characters = overlap_characters

    def chunk_text(
        self,
        text,
        document_id,
        page_number,
        course_id=None,
    ):
        text = text.strip()

        if not text:
            return []

        chunks = []

        start = 0
        chunk_index = 1

        while start < len(text):
            end = start + self.max_characters

            chunk_text = text[start:end].strip()

            chunks.append(
                {
                    "chunk_id": (
                        f"{document_id}"
                        f"-page-{page_number}"
                        f"-chunk-{chunk_index}"
                    ),
                    "course_id": course_id,
                    "document_id": document_id,
                    "page_number": page_number,
                    "chunk_index": chunk_index,
                    "text": chunk_text,
                }
            )

            if end >= len(text):
                break

            start = end - self.overlap_characters
            chunk_index += 1

        return chunks

    def chunk_pages(
        self,
        pages,
        document_id,
        course_id=None,
    ):
        all_chunks = []

        for page in pages:
            page_number = page["page_number"]
            text = self._get_page_text(page)

            page_chunks = self.chunk_text(
                text=text,
                document_id=document_id,
                page_number=page_number,
                course_id=course_id,
            )

            all_chunks.extend(page_chunks)

        return all_chunks

    def _get_page_text(self, page):
        if "text" in page:
            return page.get("text", "")

        data = page.get("data")

        if not data:
            return ""

        parts = []

        title = data.get("title")

        if title:
            parts.append(title)

        body_text = data.get("body_text", [])

        for item in body_text:
            parts.append(item)

        code = data.get("code")

        if code:
            parts.append(code)

        instructional_visual = data.get(
            "instructional_visual"
        )

        if instructional_visual:
            parts.append(
                instructional_visual
            )

        return "\n".join(parts)