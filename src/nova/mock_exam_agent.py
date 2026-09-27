import re

from .course_router import CourseRouter
from .qcm_agent import QCMAgent


class MockExamAgent:
    def __init__(
        self,
        vector_store,
        model="qwen2.5vl:3b",
    ):
        self.model = model
        self.vector_store = vector_store

        self.course_router = CourseRouter()

        self.qcm_agent = QCMAgent(
            vector_store=vector_store,
            model=model,
        )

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

    def _extract_statements(
        self,
        source_label,
        document_id,
        page_number,
        source_text,
    ):
        parts = re.split(
            r"\n+|(?<=[.!?])\s+",
            source_text,
        )

        ignored_headings = {
            "overview",
            "requirements",
            "learning objectives",
            "technical specifications",
            "submission guidelines",
            "grading rubric",
        }

        statements = []
        seen = set()

        for index, part in enumerate(
            parts,
            start=1,
        ):
            statement = (
                part
                .strip()
                .lstrip(
                    "•-* "
                )
                .strip()
            )

            if not statement:
                continue

            normalized = (
                self._normalize_text(
                    statement
                )
            )

            if (
                normalized
                in ignored_headings
            ):
                continue

            if (
                normalized.startswith(
                    "assignment 2:"
                )
            ):
                continue

            if len(statement) < 25:
                continue

            if len(statement) > 350:
                continue

            if normalized in seen:
                continue

            seen.add(
                normalized
            )

            statements.append(
                {
                    "statement_id": (
                        f"{source_label}-"
                        f"{index}"
                    ),
                    "source": (
                        source_label
                    ),
                    "document_id": (
                        document_id
                    ),
                    "page_number": (
                        page_number
                    ),
                    "text": (
                        statement
                    ),
                }
            )

        return statements

    def _is_applied_requirement(
        self,
        statement,
    ):
        normalized = (
            self._normalize_text(
                statement
            )
        )

        strong_terms = [
            "css grid",
            "flexbox",
            "mobile-first",
            "media query",
            "design system",
            "relative units",
            "no horizontal scrolling",
            "broken/overlapping",
            "320px",
            "1440px",
        ]

        return any(
            term in normalized
            for term in strong_terms
        )

    def _is_good_short_answer_statement(
        self,
        statement,
    ):
        normalized = (
            self._normalize_text(
                statement
            )
        )

        useful_terms = [
            "css grid",
            "flexbox",
            "mobile-first",
            "media query",
            "relative units",
            "design system",
            "spacing scale",
            "responsive",
            "layout",
            "github",
            "screenshots",
            "grading",
            "content",
            "sections",
        ]

        return any(
            term in normalized
            for term in useful_terms
        )

    def _select_applied_questions(
        self,
        statements,
        excluded_evidence,
        count=3,
    ):
        selected = []
        used = set()

        # First pass:
        # choose strong implementation requirements.
        for statement in statements:
            if len(selected) >= count:
                break

            normalized = (
                self._normalize_text(
                    statement["text"]
                )
            )

            if (
                normalized
                in excluded_evidence
            ):
                continue

            if normalized in used:
                continue

            if not self._is_applied_requirement(
                statement["text"]
            ):
                continue

            used.add(
                normalized
            )

            selected.append(
                {
                    "question": (
                        "Applied task: explain how "
                        "you would make your solution "
                        "satisfy this exact course "
                        "requirement:\n"
                        f"\"{statement['text']}\""
                    ),
                    "answer": (
                        "A correct response must "
                        "explicitly demonstrate this "
                        "requirement: "
                        f"{statement['text']}"
                    ),
                    "source": (
                        statement["source"]
                    ),
                    "evidence": (
                        statement["text"]
                    ),
                }
            )

        # Second pass:
        # if we still need questions, use other
        # explicit course statements rather than fail.
        if len(selected) < count:
            for statement in statements:
                if len(selected) >= count:
                    break

                normalized = (
                    self._normalize_text(
                        statement["text"]
                    )
                )

                if (
                    normalized
                    in excluded_evidence
                ):
                    continue

                if normalized in used:
                    continue

                used.add(
                    normalized
                )

                selected.append(
                    {
                        "question": (
                            "Applied task: describe "
                            "how this course statement "
                            "would influence your "
                            "solution:\n"
                            f"\"{statement['text']}\""
                        ),
                        "answer": (
                            "The response should remain "
                            "consistent with this exact "
                            "course statement: "
                            f"{statement['text']}"
                        ),
                        "source": (
                            statement["source"]
                        ),
                        "evidence": (
                            statement["text"]
                        ),
                    }
                )

        return selected

    def _select_short_questions(
        self,
        statements,
        excluded_evidence,
        count=4,
    ):
        selected = []
        used = set()

        # First pass:
        # prefer useful conceptual statements.
        for statement in statements:
            if len(selected) >= count:
                break

            normalized = (
                self._normalize_text(
                    statement["text"]
                )
            )

            if (
                normalized
                in excluded_evidence
            ):
                continue

            if normalized in used:
                continue

            if not (
                self
                ._is_good_short_answer_statement(
                    statement["text"]
                )
            ):
                continue

            used.add(
                normalized
            )

            selected.append(
                {
                    "question": (
                        "Explain in your own words "
                        "what the following course "
                        "statement means:\n"
                        f"\"{statement['text']}\""
                    ),
                    "answer": (
                        statement["text"]
                    ),
                    "source": (
                        statement["source"]
                    ),
                    "evidence": (
                        statement["text"]
                    ),
                }
            )

        # Second pass:
        # fill remaining slots using other
        # grounded statements.
        if len(selected) < count:
            for statement in statements:
                if len(selected) >= count:
                    break

                normalized = (
                    self._normalize_text(
                        statement["text"]
                    )
                )

                if (
                    normalized
                    in excluded_evidence
                ):
                    continue

                if normalized in used:
                    continue

                used.add(
                    normalized
                )

                selected.append(
                    {
                        "question": (
                            "According to the course "
                            "material, what is stated "
                            "in the following point?\n"
                            f"\"{statement['text']}\""
                        ),
                        "answer": (
                            statement["text"]
                        ),
                        "source": (
                            statement["source"]
                        ),
                        "evidence": (
                            statement["text"]
                        ),
                    }
                )

        return selected

    def generate(
        self,
        query,
        course_id=None,
    ):
        selected_course_id = (
            course_id
        )

        # -----------------------------
        # Step 1: Determine course
        # -----------------------------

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
                    "exam": None,
                    "sources": [],
                    "error": routing_result[
                        "error"
                    ],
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
                    "exam": None,
                    "sources": [],
                    "error": (
                        "Could not determine "
                        "the course"
                    ),
                }

        # -----------------------------
        # Step 2: Load course material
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
                "exam": None,
                "sources": [],
                "error": (
                    "No indexed material found "
                    "for this course"
                ),
            }

        course_chunks.sort(
            key=lambda chunk: (
                chunk.get(
                    "document_id",
                    "",
                ),
                chunk.get(
                    "page_number"
                ) or 0,
                chunk.get(
                    "chunk_index"
                ) or 0,
            )
        )

        # -----------------------------
        # Step 3: Build source map
        # -----------------------------

        sources = []
        all_statements = []

        for number, chunk in enumerate(
            course_chunks,
            start=1,
        ):
            source_label = (
                f"Source {number}"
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

            statements = (
                self._extract_statements(
                    source_label=(
                        source_label
                    ),
                    document_id=(
                        chunk[
                            "document_id"
                        ]
                    ),
                    page_number=(
                        chunk[
                            "page_number"
                        ]
                    ),
                    source_text=(
                        chunk["text"]
                    ),
                )
            )

            all_statements.extend(
                statements
            )

        if not all_statements:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "exam": None,
                "sources": sources,
                "error": (
                    "No usable course "
                    "statements found"
                ),
            }

        # -----------------------------
        # Step 4: Create MCQ section
        # -----------------------------

        qcm_query = (
            "Make me 5 QCM questions "
            f"for this mock exam. {query}"
        )

        qcm_result = (
            self.qcm_agent.generate(
                query=qcm_query,
                course_id=(
                    selected_course_id
                ),
                top_k=8,
            )
        )

        mcq_questions = (
            qcm_result.get(
                "questions",
                [],
            )
        )

        if len(mcq_questions) < 5:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "exam": None,
                "sources": sources,
                "error": (
                    "Could not create 5 "
                    "grounded multiple-choice "
                    "questions"
                ),
            }

        # -----------------------------
        # Step 5: Track MCQ evidence
        # -----------------------------

        excluded_evidence = set()

        for item in mcq_questions:
            evidence = item.get(
                "evidence",
                "",
            )

            if evidence:
                excluded_evidence.add(
                    self._normalize_text(
                        evidence
                    )
                )

        # -----------------------------
        # Step 6: Applied questions FIRST
        # -----------------------------

        applied_questions = (
            self._select_applied_questions(
                statements=(
                    all_statements
                ),
                excluded_evidence=(
                    excluded_evidence
                ),
                count=3,
            )
        )

        if len(
            applied_questions
        ) < 3:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "exam": None,
                "sources": sources,
                "error": (
                    "Not enough grounded material "
                    "for 3 Applied Questions"
                ),
            }

        for item in applied_questions:
            excluded_evidence.add(
                self._normalize_text(
                    item["evidence"]
                )
            )

        # -----------------------------
        # Step 7: Short Answer questions
        # -----------------------------

        short_questions = (
            self._select_short_questions(
                statements=(
                    all_statements
                ),
                excluded_evidence=(
                    excluded_evidence
                ),
                count=4,
            )
        )

        if len(
            short_questions
        ) < 4:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "exam": None,
                "sources": sources,
                "error": (
                    "Not enough grounded material "
                    "for 4 Short Answer questions"
                ),
            }

        # -----------------------------
        # Step 8: Format final exam
        # -----------------------------

        exam_lines = []

        exam_lines.append(
            (
                f"{selected_course_id} "
                "Mock Exam"
            )
        )

        exam_lines.append(
            (
                "This practice exam is generated "
                "only from indexed course material."
            )
        )

        exam_lines.append(
            ""
        )

        question_number = 1

        # Section A

        exam_lines.append(
            "Section A - Multiple Choice"
        )

        exam_lines.append(
            "---------------------------"
        )

        for item in mcq_questions:
            exam_lines.append(
                (
                    f"{question_number}. "
                    f"{item['question']}"
                )
            )

            options = item[
                "options"
            ]

            exam_lines.append(
                f"A. {options['A']}"
            )

            exam_lines.append(
                f"B. {options['B']}"
            )

            exam_lines.append(
                f"C. {options['C']}"
            )

            exam_lines.append(
                f"D. {options['D']}"
            )

            correct_letter = (
                item[
                    "correct_answer"
                ]
            )

            correct_text = (
                options[
                    correct_letter
                ]
            )

            exam_lines.append(
                (
                    "Model answer: "
                    f"{correct_letter}. "
                    f"{correct_text} "
                    f"[{item['source']}]"
                )
            )

            exam_lines.append(
                ""
            )

            question_number += 1

        # Section B

        exam_lines.append(
            "Section B - Short Answer"
        )

        exam_lines.append(
            "------------------------"
        )

        for item in short_questions:
            exam_lines.append(
                (
                    f"{question_number}. "
                    f"{item['question']}"
                )
            )

            exam_lines.append(
                (
                    "Model answer: "
                    f"{item['answer']} "
                    f"[{item['source']}]"
                )
            )

            exam_lines.append(
                ""
            )

            question_number += 1

        # Section C

        exam_lines.append(
            "Section C - Applied Questions"
        )

        exam_lines.append(
            "-----------------------------"
        )

        for item in applied_questions:
            exam_lines.append(
                (
                    f"{question_number}. "
                    f"{item['question']}"
                )
            )

            exam_lines.append(
                (
                    "Model answer: "
                    f"{item['answer']} "
                    f"[{item['source']}]"
                )
            )

            exam_lines.append(
                ""
            )

            question_number += 1

        final_exam = "\n".join(
            exam_lines
        )

        return {
            "success": True,
            "course_id": (
                selected_course_id
            ),
            "exam": (
                final_exam
            ),
            "sources": sources,
            "error": None,
        }