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

    def _normalize_text(self, text):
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

        # First try exact normalized matching.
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

        # Fallback: strong word overlap.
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
                f"lecture-{lecture_number:02d}"
            )

            for chunk in chunks:
                document_id = (
                    chunk["document_id"]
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
                    chunk["document_id"]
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
        selected_course_id = course_id

        # -----------------------------
        # Step 1: Determine course
        # -----------------------------

        if selected_course_id is None:
            routing_result = (
                self.course_router.route(
                    query
                )
            )

            if not routing_result["success"]:
                return {
                    "success": False,
                    "course_id": None,
                    "document_id": None,
                    "summary": None,
                    "sources": [],
                    "error": routing_result[
                        "error"
                    ],
                }

            selected_course_id = (
                routing_result["course_id"]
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

        # -----------------------------
        # Step 2: Get course chunks
        # -----------------------------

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
                    "No indexed material found "
                    "for this course"
                ),
            }

        # -----------------------------
        # Step 3: Identify document
        # -----------------------------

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
                    "Could not identify the "
                    "document to summarize"
                ),
            }

        document_chunks = [
            chunk
            for chunk in course_chunks
            if chunk["document_id"]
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

        # -----------------------------
        # Step 4: Build context
        # -----------------------------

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
            ] = chunk["text"]

            context_parts.append(
                f"[{source_label}]\n"
                f"Page: "
                f"{chunk['page_number']}\n"
                f"Content:\n"
                f"{chunk['text']}"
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

        # -----------------------------
        # Step 5: First summary pass
        # -----------------------------

        prompt = f"""
You are the Summarizer Agent for Nova AI.

Summarize the ENTIRE university document using
ONLY the provided material.

Return valid JSON only.

Use exactly this structure:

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
- Cover the whole document, not only the first page.
- Preserve important information from every section.
- If the document contains requirements, include them.
- If the document contains technical specifications,
  include them.
- If the document contains submission instructions,
  include them.
- If the document contains a grading rubric or grading
  criteria, include the important grading information.
- Avoid repeating the same point.
- Keep explanations clear and concise.
- Every summary point must contain supporting evidence.
- Evidence must copy a short phrase from the supplied
  document as closely as possible.
- Do not write source labels.
- Python will determine citations from the evidence.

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

            title = data.get(
                "title",
                "",
            ).strip()

            overview = data.get(
                "overview",
                {},
            )

            overview_text = (
                overview.get(
                    "text",
                    "",
                ).strip()
            )

            overview_evidence = (
                overview.get(
                    "evidence",
                    "",
                ).strip()
            )

            points = data.get(
                "points",
                [],
            )

            summary_lines = []
            used_sources = set()

            if title:
                summary_lines.append(
                    title
                )

            if overview_text:
                overview_source = (
                    self
                    ._find_source_for_evidence(
                        overview_evidence,
                        source_contents,
                    )
                )

                if overview_source:
                    used_sources.add(
                        overview_source
                    )

                    summary_lines.append(
                        (
                            f"{overview_text} "
                            f"[{overview_source}]"
                        )
                    )
                else:
                    summary_lines.append(
                        overview_text
                    )

            point_number = 1

            for point in points:
                text = point.get(
                    "text",
                    "",
                ).strip()

                evidence = point.get(
                    "evidence",
                    "",
                ).strip()

                if not text:
                    continue

                source_label = (
                    self
                    ._find_source_for_evidence(
                        evidence,
                        source_contents,
                    )
                )

                if source_label:
                    used_sources.add(
                        source_label
                    )

                    summary_lines.append(
                        (
                            f"{point_number}. "
                            f"{text} "
                            f"[{source_label}]"
                        )
                    )
                else:
                    summary_lines.append(
                        (
                            f"{point_number}. "
                            f"{text} "
                            "[Unverified]"
                        )
                    )

                point_number += 1

            # -----------------------------
            # Step 6: Coverage check
            # -----------------------------

            missing_sources = [
                source_label
                for source_label
                in source_contents
                if source_label
                not in used_sources
            ]

            # -----------------------------
            # Step 7: Fill missing coverage
            # -----------------------------

            if missing_sources:
                missing_parts = []

                for source_label in (
                    missing_sources
                ):
                    missing_parts.append(
                        (
                            f"[{source_label}]\n"
                            f"{source_contents[source_label]}"
                        )
                    )

                missing_context = (
                    "\n\n".join(
                        missing_parts
                    )
                )

                coverage_prompt = f"""
You are checking a university document summary.

The first summary did not include important
information from the source material below.

Extract the important UNIQUE information that
should be added to make the summary complete.

Return valid JSON only.

Use exactly:

{{
    "points": [
        {{
            "text": "",
            "evidence": ""
        }}
    ]
}}

Rules:

- Use ONLY the supplied material.
- Do not invent information.
- Include important requirements.
- Include submission rules if present.
- Include grading criteria or rubric information
  if present.
- Do not repeat generic information already likely
  covered elsewhere.
- Every point must include a short supporting phrase
  copied as closely as possible into "evidence".
- Do not write source labels.

MISSING SOURCE MATERIAL:

{missing_context}
"""

                coverage_response = chat(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": (
                                coverage_prompt
                            ),
                        }
                    ],
                    format="json",
                    options={
                        "temperature": 0,
                        "num_ctx": 8192,
                    },
                )

                coverage_data = (
                    json.loads(
                        coverage_response
                        .message
                        .content
                    )
                )

                coverage_points = (
                    coverage_data.get(
                        "points",
                        [],
                    )
                )

                for point in (
                    coverage_points
                ):
                    text = point.get(
                        "text",
                        "",
                    ).strip()

                    evidence = point.get(
                        "evidence",
                        "",
                    ).strip()

                    if not text:
                        continue

                    source_label = (
                        self
                        ._find_source_for_evidence(
                            evidence,
                            source_contents,
                        )
                    )

                    if (
                        source_label
                        not in missing_sources
                    ):
                        continue

                    used_sources.add(
                        source_label
                    )

                    summary_lines.append(
                        (
                            f"{point_number}. "
                            f"{text} "
                            f"[{source_label}]"
                        )
                    )

                    point_number += 1

            if not summary_lines:
                raise ValueError(
                    "No summary was generated"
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
                "error": str(error),
            }