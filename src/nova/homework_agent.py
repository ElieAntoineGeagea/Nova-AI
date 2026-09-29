import json
import re

from ollama import chat

from .course_router import CourseRouter
from .retrieval_manager import RetrievalManager


class HomeworkAgent:
    def __init__(
        self,
        vector_store,
        model="qwen2.5vl:3b",
    ):
        self.model = model
        self.vector_store = vector_store

        self.course_router = CourseRouter()
        self.retrieval_manager = RetrievalManager()

    def _normalize_text(
        self,
        text,
    ):
        text = text.lower()

        text = text.replace(
            "–",
            "-",
        )
        text = text.replace(
            "—",
            "-",
        )
        text = text.replace(
            "•",
            " ",
        )

        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()

    def _detect_assignment_target(
        self,
        query,
    ):
        query_lower = query.lower()

        assignment_match = re.search(
            r"\bassignment\s*(\d+)\b",
            query_lower,
        )

        if assignment_match:
            number = int(
                assignment_match.group(1)
            )

            return (
                f"assignment-{number:02d}"
            )

        return None

    def _get_document_chunks(
        self,
        course_id,
        target_fragment,
    ):
        course_chunks = (
            self.vector_store
            .get_chunks_by_course(
                course_id
            )
        )

        document_chunks = [
            chunk
            for chunk in course_chunks
            if target_fragment
            in chunk[
                "document_id"
            ].lower()
        ]

        document_chunks.sort(
            key=lambda chunk: (
                chunk.get(
                    "page_number"
                ) or 0,
                chunk.get(
                    "chunk_index"
                ) or 0,
                chunk.get(
                    "chunk_id",
                    "",
                ),
            )
        )

        return document_chunks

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

        if len(
            evidence_words
        ) < 4:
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
                len(
                    common_words
                )
                / len(
                    evidence_words
                )
            )

            if score > best_score:
                best_score = score
                best_source = (
                    source_label
                )

        if best_score >= 0.8:
            return best_source

        return None

    def help(
        self,
        query,
        course_id=None,
        top_k=5,
    ):
        selected_course_id = (
            course_id
        )

        # --------------------------------
        # Step 1:
        # Determine the course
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
                    "response": None,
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

            if (
                selected_course_id
                is None
            ):
                return {
                    "success": False,
                    "course_id": None,
                    "response": None,
                    "sources": [],
                    "error": (
                        "Could not determine "
                        "the course"
                    ),
                }

        # --------------------------------
        # Step 2:
        # Detect explicit assignment
        # --------------------------------

        assignment_target = (
            self._detect_assignment_target(
                query
            )
        )

        # --------------------------------
        # Step 3A:
        # Explicit assignment targeting
        # --------------------------------

        if assignment_target:
            document_chunks = (
                self._get_document_chunks(
                    course_id=(
                        selected_course_id
                    ),
                    target_fragment=(
                        assignment_target
                    ),
                )
            )

            if not document_chunks:
                return {
                    "success": False,
                    "course_id": (
                        selected_course_id
                    ),
                    "response": None,
                    "sources": [],
                    "error": (
                        "The requested assignment "
                        "is not indexed for this "
                        "course"
                    ),
                }

            # Use the entire assignment.
            #
            # Assignments are short documents,
            # so this ensures Nova does not miss
            # requirements that happen to be in
            # another chunk, especially submission
            # instructions.
            retrieval_result = {
                "success": True,
                "results": (
                    document_chunks
                ),
                "method": (
                    "assignment_document"
                ),
                "target": (
                    assignment_target
                ),
                "error": None,
            }

        # --------------------------------
        # Step 3B:
        # General homework retrieval
        # --------------------------------

        else:
            retrieval_result = (
                self.retrieval_manager
                .search_store(
                    query=query,
                    vector_store=(
                        self.vector_store
                    ),
                    course_id=(
                        selected_course_id
                    ),
                    top_k=top_k,
                )
            )

            if not retrieval_result[
                "success"
            ]:
                return {
                    "success": False,
                    "course_id": (
                        selected_course_id
                    ),
                    "response": None,
                    "sources": [],
                    "error": (
                        retrieval_result[
                            "error"
                        ]
                    ),
                }

        # --------------------------------
        # Step 4:
        # Build grounded context
        # --------------------------------

        context_parts = []
        sources = []
        source_contents = {}

        for number, chunk in enumerate(
            retrieval_result[
                "results"
            ],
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
                    f"Document: "
                    f"{chunk['document_id']}\n"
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
        # Generate homework plan
        # --------------------------------

        prompt = f"""
You are the Homework Agent for Nova AI.

Help the student work through the homework using
ONLY the provided university material.

Return valid JSON only.

Use exactly this structure:

{{
    "task_summary": {{
        "text": "",
        "evidence": ""
    }},
    "steps": [
        {{
            "instruction": "",
            "type": "requirement",
            "evidence": ""
        }}
    ]
}}

The "type" must be either:

"requirement"
or
"suggestion"

Definitions:

requirement:
Something explicitly required or stated in the
provided university material.

suggestion:
A practical workflow step that helps the student
complete the assignment but is not itself an
explicit assignment requirement.

Rules:

- Use only the supplied course material.
- Do not invent assignment requirements.
- Preserve ALL important assignment requirements.
- Preserve ALL submission requirements.
- Do not omit submission requirements simply
  because they appear in a different source chunk.
- Include required files, links, screenshots,
  repository requirements, ZIP requirements,
  or other deliverables when they are stated.
- Preserve important technical constraints.
- Break the work into manageable steps.
- For every requirement, provide a short phrase
  from the supplied material as evidence.
- The evidence should copy the source wording as
  closely as possible.
- For a suggestion, set evidence to an empty string.
- Do not present a suggestion as if the professor
  explicitly required it.
- Do not write source labels yourself.
- Python will attach citations to verified
  requirements.
- Keep the plan practical and concise.

COURSE MATERIAL:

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
                },
            )

            data = json.loads(
                response.message.content
            )

            response_lines = []

            # --------------------------------
            # Task summary
            # --------------------------------

            task_summary = data.get(
                "task_summary",
                {},
            )

            summary_text = (
                task_summary.get(
                    "text",
                    "",
                )
                .strip()
            )

            summary_evidence = (
                task_summary.get(
                    "evidence",
                    "",
                )
                .strip()
            )

            if summary_text:
                summary_source = (
                    self._find_source_for_evidence(
                        summary_evidence,
                        source_contents,
                    )
                )

                if summary_source:
                    response_lines.append(
                        (
                            f"{summary_text} "
                            f"[{summary_source}]"
                        )
                    )
                else:
                    response_lines.append(
                        summary_text
                    )

            # --------------------------------
            # Homework requirements / steps
            # --------------------------------

            steps = data.get(
                "steps",
                [],
            )

            for number, step in enumerate(
                steps,
                start=1,
            ):
                instruction = (
                    step.get(
                        "instruction",
                        "",
                    )
                    .strip()
                )

                step_type = (
                    step.get(
                        "type",
                        "suggestion",
                    )
                    .strip()
                    .lower()
                )

                evidence = (
                    step.get(
                        "evidence",
                        "",
                    )
                    .strip()
                )

                if not instruction:
                    continue

                if (
                    step_type
                    == "requirement"
                ):
                    source_label = (
                        self._find_source_for_evidence(
                            evidence,
                            source_contents,
                        )
                    )

                    if (
                        source_label
                        is None
                    ):
                        response_lines.append(
                            (
                                f"{number}. "
                                f"{instruction} "
                                "[Unverified requirement]"
                            )
                        )

                    else:
                        response_lines.append(
                            (
                                f"{number}. "
                                f"{instruction} "
                                f"[{source_label}]"
                            )
                        )

                else:
                    response_lines.append(
                        (
                            f"{number}. "
                            f"{instruction} "
                            "[Suggested workflow]"
                        )
                    )

            if not response_lines:
                raise ValueError(
                    "No homework response "
                    "generated"
                )

            final_response = "\n".join(
                response_lines
            )

            return {
                "success": True,
                "course_id": (
                    selected_course_id
                ),
                "response": (
                    final_response
                ),
                "sources": sources,
                "retrieval": (
                    retrieval_result
                ),
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "response": None,
                "sources": sources,
                "retrieval": (
                    retrieval_result
                ),
                "error": str(
                    error
                ),
            }