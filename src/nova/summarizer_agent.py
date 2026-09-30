import json
import re

from ollama import chat

from .course_router import CourseRouter


class SummarizerAgent:
    def __init__(
        self,
        vector_store,
        model="qwen2.5vl:3b",
    ):
        self.model = model
        self.vector_store = vector_store
        self.course_router = CourseRouter()

    def _normalize_text(
        self,
        text,
    ):
        text = text.lower()

        text = text.replace("–", "-")
        text = text.replace("—", "-")
        text = text.replace("•", " ")

        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()

    def _word_set(
        self,
        text,
    ):
        normalized = self._normalize_text(
            text
        )

        words = re.findall(
            r"[a-z0-9]+",
            normalized,
        )

        ignored_words = {
            "a",
            "an",
            "and",
            "are",
            "as",
            "at",
            "be",
            "by",
            "for",
            "from",
            "in",
            "is",
            "it",
            "of",
            "on",
            "or",
            "that",
            "the",
            "this",
            "to",
            "used",
            "using",
            "with",
        }

        return {
            word
            for word in words
            if word not in ignored_words
        }

    def _is_duplicate_point(
        self,
        text,
        accepted_points,
    ):
        new_words = self._word_set(
            text
        )

        if not new_words:
            return True

        for existing_text in accepted_points:
            existing_words = (
                self._word_set(
                    existing_text
                )
            )

            if not existing_words:
                continue

            common_words = (
                new_words
                & existing_words
            )

            smaller_size = min(
                len(new_words),
                len(existing_words),
            )

            if smaller_size == 0:
                continue

            overlap = (
                len(common_words)
                / smaller_size
            )

            # Only remove extremely similar
            # points. Distinct concepts that
            # share vocabulary are preserved.
            if overlap >= 0.92:
                return True

        return False

    def _find_source_for_evidence(
        self,
        evidence,
        source_contents,
    ):
        if not evidence:
            return None

        normalized_evidence = (
            self._normalize_text(
                evidence
            )
        )

        if not normalized_evidence:
            return None

        # --------------------------------
        # Exact normalized match
        # --------------------------------

        for source_label, content in (
            source_contents.items()
        ):
            normalized_content = (
                self._normalize_text(
                    content
                )
            )

            if (
                normalized_evidence
                in normalized_content
            ):
                return source_label

        # --------------------------------
        # Strong word-overlap fallback
        # --------------------------------

        evidence_words = set(
            re.findall(
                r"[a-z0-9]+",
                normalized_evidence,
            )
        )

        if len(evidence_words) < 4:
            return None

        best_source = None
        best_score = 0

        for source_label, content in (
            source_contents.items()
        ):
            normalized_content = (
                self._normalize_text(
                    content
                )
            )

            content_words = set(
                re.findall(
                    r"[a-z0-9]+",
                    normalized_content,
                )
            )

            common_words = (
                evidence_words
                & content_words
            )

            score = (
                len(common_words)
                / len(evidence_words)
            )

            if score > best_score:
                best_score = score
                best_source = source_label

        if best_score >= 0.8:
            return best_source

        return None

    def _find_target_document(
        self,
        query,
        chunks,
    ):
        query_lower = query.lower()

        lecture_match = re.search(
            r"\blecture\s*(\d+)\b",
            query_lower,
        )

        if lecture_match:
            lecture_number = int(
                lecture_match.group(1)
            )

            target = (
                f"lecture-"
                f"{lecture_number:02d}"
            )

            for chunk in chunks:
                document_id = (
                    chunk[
                        "document_id"
                    ]
                )

                if (
                    target
                    in document_id.lower()
                ):
                    return document_id

        assignment_match = re.search(
            r"\bassignment\s*(\d+)\b",
            query_lower,
        )

        if assignment_match:
            assignment_number = int(
                assignment_match.group(1)
            )

            target = (
                f"assignment-"
                f"{assignment_number:02d}"
            )

            for chunk in chunks:
                document_id = (
                    chunk[
                        "document_id"
                    ]
                )

                if (
                    target
                    in document_id.lower()
                ):
                    return document_id

        return None

    def summarize(
        self,
        query,
        course_id=None,
    ):
        selected_course_id = (
            course_id
        )

        # --------------------------------
        # Step 1:
        # Determine course
        # --------------------------------

        if selected_course_id is None:
            routing_result = (
                self.course_router.route(
                    query
                )
            )

            if not routing_result[
                "success"
            ]:
                return {
                    "success": False,
                    "course_id": None,
                    "document_id": None,
                    "summary": None,
                    "sources": [],
                    "error": (
                        routing_result[
                            "error"
                        ]
                    ),
                }

            selected_course_id = (
                routing_result[
                    "course_id"
                ]
            )

            if selected_course_id is None:
                return {
                    "success": False,
                    "course_id": None,
                    "document_id": None,
                    "summary": None,
                    "sources": [],
                    "error": (
                        "Could not determine "
                        "the course"
                    ),
                }

        # --------------------------------
        # Step 2:
        # Load course chunks
        # --------------------------------

        course_chunks = (
            self.vector_store
            .get_chunks_by_course(
                selected_course_id
            )
        )

        if not course_chunks:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "document_id": None,
                "summary": None,
                "sources": [],
                "error": (
                    "No indexed material "
                    "found for this course"
                ),
            }

        # --------------------------------
        # Step 3:
        # Identify document
        # --------------------------------

        document_id = (
            self._find_target_document(
                query,
                course_chunks,
            )
        )

        if document_id is None:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "document_id": None,
                "summary": None,
                "sources": [],
                "error": (
                    "Could not identify "
                    "the document to summarize"
                ),
            }

        document_chunks = [
            chunk
            for chunk in course_chunks
            if chunk[
                "document_id"
            ]
            == document_id
        ]

        document_chunks.sort(
            key=lambda chunk: (
                chunk.get(
                    "page_number"
                ) or 0,
                chunk.get(
                    "chunk_index"
                ) or 0,
            )
        )

        # --------------------------------
        # Step 4:
        # Build complete document context
        # --------------------------------

        context_parts = []
        sources = []
        source_contents = {}

        for number, chunk in enumerate(
            document_chunks,
            start=1,
        ):
            source_label = (
                f"Source {number}"
            )

            source_contents[
                source_label
            ] = chunk[
                "text"
            ]

            context_parts.append(
                (
                    f"[{source_label}]\n"
                    f"Page: "
                    f"{chunk['page_number']}\n"
                    f"Content:\n"
                    f"{chunk['text']}"
                )
            )

            sources.append(
                {
                    "source": (
                        source_label
                    ),
                    "document_id": (
                        chunk[
                            "document_id"
                        ]
                    ),
                    "page_number": (
                        chunk[
                            "page_number"
                        ]
                    ),
                    "chunk_id": (
                        chunk[
                            "chunk_id"
                        ]
                    ),
                }
            )

        context = "\n\n".join(
            context_parts
        )

        # --------------------------------
        # Step 5:
        # ONE model call
        # --------------------------------

        prompt = f"""
You are the Summarizer Agent for Nova AI.

Create a complete but concise study summary of
the ENTIRE university document.

Use ONLY the supplied document.

Return valid JSON only.

Use exactly:

{{
    "title": "",
    "overview": {{
        "text": "",
        "evidence": ""
    }},
    "points": [
        {{
            "text": "",
            "evidence": ""
        }}
    ]
}}

Rules:

- Do not use outside knowledge.
- Do not invent information.
- Read the entire document.
- Cover material from the beginning, middle,
  and end of the document.
- The overview must state the main foundational
  idea of the document.
- Preserve important definitions.
- Preserve important terminology.
- Preserve important components or relationships.
- Preserve important properties and behavior.
- Preserve important implementation details.
- Preserve important examples when useful.
- Preserve important edge cases.
- If the document contains requirements,
  include them.
- If it contains submission instructions,
  include them.
- If it contains grading information,
  include it.
- Do not repeat the same concept twice.
- Do not make the summary excessively short.
- Aim for roughly 8 to 10 DISTINCT study points
  when the material supports that many.
- Every overview and point must contain evidence.
- Evidence must copy a short phrase from the
  supplied document as closely as possible.
- Do not write source labels.
- Python will verify every statement and attach
  citations afterward.

DOCUMENT MATERIAL:

{context}

STUDENT REQUEST:

{query}
"""

        try:
            response = chat(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                format="json",
                options={
                    "temperature": 0,
                    "num_ctx": 8192,
                },
            )

            data = json.loads(
                response.message.content
            )

            title = (
                data.get(
                    "title",
                    "",
                )
                .strip()
            )

            overview = data.get(
                "overview",
                {},
            )

            overview_text = (
                overview.get(
                    "text",
                    "",
                )
                .strip()
            )

            overview_evidence = (
                overview.get(
                    "evidence",
                    "",
                )
                .strip()
            )

            summary_lines = []
            accepted_points = []

            # --------------------------------
            # Title
            # --------------------------------

            if title:
                summary_lines.append(
                    title
                )

            # --------------------------------
            # Verified overview
            # --------------------------------

            if (
                overview_text
                and overview_evidence
            ):
                overview_source = (
                    self
                    ._find_source_for_evidence(
                        overview_evidence,
                        source_contents,
                    )
                )

                if overview_source:
                    summary_lines.append(
                        (
                            f"{overview_text} "
                            f"[{overview_source}]"
                        )
                    )

                    accepted_points.append(
                        overview_text
                    )

            # --------------------------------
            # Verified unique study points
            # --------------------------------

            verified_points = []

            for point in data.get(
                "points",
                [],
            ):
                text = (
                    point.get(
                        "text",
                        "",
                    )
                    .strip()
                )

                evidence = (
                    point.get(
                        "evidence",
                        "",
                    )
                    .strip()
                )

                if (
                    not text
                    or not evidence
                ):
                    continue

                source_label = (
                    self
                    ._find_source_for_evidence(
                        evidence,
                        source_contents,
                    )
                )

                # Do not show unsupported claims.
                if source_label is None:
                    continue

                # Remove only near-identical points.
                if self._is_duplicate_point(
                    text,
                    accepted_points,
                ):
                    continue

                accepted_points.append(
                    text
                )

                verified_points.append(
                    {
                        "text": text,
                        "source": (
                            source_label
                        ),
                    }
                )

            if not verified_points:
                raise ValueError(
                    "No verified summary "
                    "points were generated"
                )

            # --------------------------------
            # Step 6:
            # Format final summary
            # --------------------------------

            for number, point in enumerate(
                verified_points,
                start=1,
            ):
                summary_lines.append(
                    (
                        f"{number}. "
                        f"{point['text']} "
                        f"[{point['source']}]"
                    )
                )

            final_summary = "\n".join(
                summary_lines
            )

            return {
                "success": True,
                "course_id": (
                    selected_course_id
                ),
                "document_id": (
                    document_id
                ),
                "summary": (
                    final_summary
                ),
                "sources": sources,
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "document_id": (
                    document_id
                ),
                "summary": None,
                "sources": sources,
                "error": str(
                    error
                ),
            }