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
        chunk_id,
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
                    "chunk_id": (
                        chunk_id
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
            "accessibility",
            "semantic",
            "responsive",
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
            "accessibility",
            "semantic",
            "html",
            "css",
            "client-server",
            "url",
        ]

        return any(
            term in normalized
            for term in useful_terms
        )

    def _available_statements(
        self,
        statements,
        excluded_evidence,
        predicate=None,
    ):
        available = []

        for statement in statements:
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

            if (
                predicate is not None
                and not predicate(
                    statement["text"]
                )
            ):
                continue

            available.append(
                statement
            )

        return available

    def _select_diverse_statements(
        self,
        statements,
        count,
    ):
        selected = []
        selected_texts = set()
        used_documents = set()

        # --------------------------------
        # First pass:
        # Prefer different documents
        # --------------------------------

        for statement in statements:
            if len(selected) >= count:
                break

            normalized = (
                self._normalize_text(
                    statement["text"]
                )
            )

            document_id = (
                statement[
                    "document_id"
                ]
            )

            if normalized in selected_texts:
                continue

            if document_id in used_documents:
                continue

            selected.append(
                statement
            )

            selected_texts.add(
                normalized
            )

            used_documents.add(
                document_id
            )

        # --------------------------------
        # Second pass:
        # Fill remaining positions
        # --------------------------------

        if len(selected) < count:
            for statement in statements:
                if len(selected) >= count:
                    break

                normalized = (
                    self._normalize_text(
                        statement["text"]
                    )
                )

                if normalized in selected_texts:
                    continue

                selected.append(
                    statement
                )

                selected_texts.add(
                    normalized
                )

        return selected

    def _select_applied_questions(
        self,
        statements,
        excluded_evidence,
        count=3,
    ):
        strong_candidates = (
            self._available_statements(
                statements=statements,
                excluded_evidence=(
                    excluded_evidence
                ),
                predicate=(
                    self._is_applied_requirement
                ),
            )
        )

        selected_statements = (
            self._select_diverse_statements(
                strong_candidates,
                count=count,
            )
        )

        # --------------------------------
        # Fallback if fewer than required
        # --------------------------------

        if len(selected_statements) < count:
            all_candidates = (
                self._available_statements(
                    statements=statements,
                    excluded_evidence=(
                        excluded_evidence
                    ),
                )
            )

            already_used = {
                self._normalize_text(
                    item["text"]
                )
                for item
                in selected_statements
            }

            remaining_candidates = [
                item
                for item
                in all_candidates
                if self._normalize_text(
                    item["text"]
                )
                not in already_used
            ]

            additional = (
                self._select_diverse_statements(
                    remaining_candidates,
                    count=(
                        count
                        - len(
                            selected_statements
                        )
                    ),
                )
            )

            selected_statements.extend(
                additional
            )

        questions = []

        for statement in (
            selected_statements[:count]
        ):
            questions.append(
                {
                    "question": (
                        "Applied task: explain how "
                        "you would apply this course "
                        "concept or requirement in "
                        "a web project:\n"
                        f"\"{statement['text']}\""
                    ),
                    "answer": (
                        "A correct response should "
                        "remain consistent with this "
                        "course statement: "
                        f"{statement['text']}"
                    ),
                    "document_id": (
                        statement[
                            "document_id"
                        ]
                    ),
                    "page_number": (
                        statement[
                            "page_number"
                        ]
                    ),
                    "chunk_id": (
                        statement[
                            "chunk_id"
                        ]
                    ),
                    "evidence": (
                        statement[
                            "text"
                        ]
                    ),
                }
            )

        return questions

    def _select_short_questions(
        self,
        statements,
        excluded_evidence,
        count=4,
    ):
        preferred_candidates = (
            self._available_statements(
                statements=statements,
                excluded_evidence=(
                    excluded_evidence
                ),
                predicate=(
                    self
                    ._is_good_short_answer_statement
                ),
            )
        )

        selected_statements = (
            self._select_diverse_statements(
                preferred_candidates,
                count=count,
            )
        )

        # --------------------------------
        # Fallback if necessary
        # --------------------------------

        if len(selected_statements) < count:
            all_candidates = (
                self._available_statements(
                    statements=statements,
                    excluded_evidence=(
                        excluded_evidence
                    ),
                )
            )

            already_used = {
                self._normalize_text(
                    item["text"]
                )
                for item
                in selected_statements
            }

            remaining_candidates = [
                item
                for item
                in all_candidates
                if self._normalize_text(
                    item["text"]
                )
                not in already_used
            ]

            additional = (
                self._select_diverse_statements(
                    remaining_candidates,
                    count=(
                        count
                        - len(
                            selected_statements
                        )
                    ),
                )
            )

            selected_statements.extend(
                additional
            )

        questions = []

        for statement in (
            selected_statements[:count]
        ):
            questions.append(
                {
                    "question": (
                        "Explain in your own words "
                        "what the following course "
                        "statement means:\n"
                        f"\"{statement['text']}\""
                    ),
                    "answer": (
                        statement[
                            "text"
                        ]
                    ),
                    "document_id": (
                        statement[
                            "document_id"
                        ]
                    ),
                    "page_number": (
                        statement[
                            "page_number"
                        ]
                    ),
                    "chunk_id": (
                        statement[
                            "chunk_id"
                        ]
                    ),
                    "evidence": (
                        statement[
                            "text"
                        ]
                    ),
                }
            )

        return questions

    def _register_source(
        self,
        source_registry,
        final_sources,
        document_id,
        page_number,
        chunk_id,
    ):
        if chunk_id:
            source_key = (
                "chunk",
                chunk_id,
            )
        else:
            source_key = (
                "location",
                document_id,
                page_number,
            )

        if source_key in source_registry:
            return (
                source_registry[
                    source_key
                ]
            )

        source_label = (
            f"Source "
            f"{len(final_sources) + 1}"
        )

        source_registry[
            source_key
        ] = source_label

        final_sources.append(
            {
                "source": (
                    source_label
                ),
                "document_id": (
                    document_id
                ),
                "page_number": (
                    page_number
                ),
                "chunk_id": (
                    chunk_id
                ),
            }
        )

        return source_label

    def generate(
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
                    "exam": None,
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
                    "exam": None,
                    "sources": [],
                    "error": (
                        "Could not determine "
                        "the course"
                    ),
                }

        # --------------------------------
        # Step 2:
        # Load indexed course material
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

        # --------------------------------
        # Step 3:
        # Extract grounded course statements
        # --------------------------------

        all_statements = []

        for number, chunk in enumerate(
            course_chunks,
            start=1,
        ):
            source_label = (
                f"Internal Source {number}"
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
                    chunk_id=(
                        chunk[
                            "chunk_id"
                        ]
                    ),
                    source_text=(
                        chunk[
                            "text"
                        ]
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
                "sources": [],
                "error": (
                    "No usable course "
                    "statements found"
                ),
            }

        # --------------------------------
        # Step 4:
        # Generate five grounded MCQs
        # --------------------------------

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
                "sources": [],
                "error": (
                    "Could not create 5 "
                    "grounded multiple-choice "
                    "questions"
                ),
            }

        # --------------------------------
        # Step 5:
        # Track used MCQ evidence
        # --------------------------------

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

        # --------------------------------
        # Step 6:
        # Select diverse applied questions
        # --------------------------------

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

        if len(applied_questions) < 3:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "exam": None,
                "sources": [],
                "error": (
                    "Not enough grounded material "
                    "for 3 Applied Questions"
                ),
            }

        for item in applied_questions:
            excluded_evidence.add(
                self._normalize_text(
                    item[
                        "evidence"
                    ]
                )
            )

        # --------------------------------
        # Step 7:
        # Select diverse short answers
        # --------------------------------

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

        if len(short_questions) < 4:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "exam": None,
                "sources": [],
                "error": (
                    "Not enough grounded material "
                    "for 4 Short Answer questions"
                ),
            }

        # --------------------------------
        # Step 8:
        # Create one consistent source map
        # --------------------------------

        source_registry = {}
        final_sources = []

        qcm_source_lookup = {
            source[
                "source"
            ]: source
            for source
            in qcm_result.get(
                "sources",
                [],
            )
        }

        for item in mcq_questions:
            original_source = (
                item.get(
                    "source"
                )
            )

            source_data = (
                qcm_source_lookup.get(
                    original_source
                )
            )

            if source_data is None:
                return {
                    "success": False,
                    "course_id": (
                        selected_course_id
                    ),
                    "exam": None,
                    "sources": [],
                    "error": (
                        "Could not map an MCQ "
                        "citation to its source"
                    ),
                }

            item[
                "exam_source"
            ] = self._register_source(
                source_registry=(
                    source_registry
                ),
                final_sources=(
                    final_sources
                ),
                document_id=(
                    source_data[
                        "document_id"
                    ]
                ),
                page_number=(
                    source_data[
                        "page_number"
                    ]
                ),
                chunk_id=(
                    source_data[
                        "chunk_id"
                    ]
                ),
            )

        for item in short_questions:
            item[
                "exam_source"
            ] = self._register_source(
                source_registry=(
                    source_registry
                ),
                final_sources=(
                    final_sources
                ),
                document_id=(
                    item[
                        "document_id"
                    ]
                ),
                page_number=(
                    item[
                        "page_number"
                    ]
                ),
                chunk_id=(
                    item[
                        "chunk_id"
                    ]
                ),
            )

        for item in applied_questions:
            item[
                "exam_source"
            ] = self._register_source(
                source_registry=(
                    source_registry
                ),
                final_sources=(
                    final_sources
                ),
                document_id=(
                    item[
                        "document_id"
                    ]
                ),
                page_number=(
                    item[
                        "page_number"
                    ]
                ),
                chunk_id=(
                    item[
                        "chunk_id"
                    ]
                ),
            )

        # --------------------------------
        # Step 9:
        # Format final exam
        # --------------------------------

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

        # =================================
        # Section A
        # =================================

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

            options = (
                item[
                    "options"
                ]
            )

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
                    f"[{item['exam_source']}]"
                )
            )

            exam_lines.append(
                ""
            )

            question_number += 1

        # =================================
        # Section B
        # =================================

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
                    f"[{item['exam_source']}]"
                )
            )

            exam_lines.append(
                ""
            )

            question_number += 1

        # =================================
        # Section C
        # =================================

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
                    f"[{item['exam_source']}]"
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
            "sources": (
                final_sources
            ),
            "error": None,
        }