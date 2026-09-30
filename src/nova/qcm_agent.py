import json
import re

from ollama import chat

from .course_router import CourseRouter
from .retrieval_manager import RetrievalManager


class QCMAgent:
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

        text = text.replace("–", "-")
        text = text.replace("—", "-")
        text = text.replace("•", " ")

        text = re.sub(
            r"\s+",
            " ",
            text,
        )

        return text.strip()

    def _detect_document_target(
        self,
        query,
    ):
        query_lower = query.lower()

        lecture_match = re.search(
            r"\blecture\s*(\d+)\b",
            query_lower,
        )

        if lecture_match:
            number = int(
                lecture_match.group(1)
            )

            return (
                f"lecture-{number:02d}"
            )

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

        if "syllabus" in query_lower:
            return "syllabus"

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
            )
        )

        return document_chunks

    def _select_representative_chunks(
        self,
        chunks,
        max_chunks=6,
    ):
        if len(chunks) <= max_chunks:
            return chunks

        selected = []
        used_indices = set()

        for position in range(
            max_chunks
        ):
            index = round(
                position
                * (len(chunks) - 1)
                / (max_chunks - 1)
            )

            if index in used_indices:
                continue

            used_indices.add(
                index
            )

            selected.append(
                chunks[index]
            )

        return selected

    def _extract_question_count(
        self,
        query,
    ):
        query_lower = query.lower()

        patterns = [
            r"\b(\d+)\s+qcm\b",
            r"\b(\d+)\s+mcq\b",
            r"\b(\d+)\s+questions?\b",
            r"\b(\d+)\s+multiple[- ]choice",
        ]

        for pattern in patterns:
            match = re.search(
                pattern,
                query_lower,
            )

            if match:
                count = int(
                    match.group(1)
                )

                return max(
                    1,
                    min(
                        count,
                        30,
                    ),
                )

        return 10

    def _extract_statements(
        self,
        source_label,
        source_text,
    ):
        parts = re.split(
            r"\n+|(?<=[.!?])\s+",
            source_text,
        )

        statements = []
        seen = set()

        ignored = {
            "overview",
            "agenda",
            "summary",
            "learning objectives",
            "key takeaways",
        }

        for part in parts:
            statement = (
                part.strip()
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

            if normalized in ignored:
                continue

            if len(statement) < 30:
                continue

            if len(statement) > 260:
                continue

            if normalized in seen:
                continue

            seen.add(
                normalized
            )

            statements.append(
                {
                    "source": (
                        source_label
                    ),
                    "text": (
                        statement
                    ),
                }
            )

        return statements

    def _statement_score(
        self,
        statement,
    ):
        text = statement[
            "text"
        ]

        word_count = len(
            re.findall(
                r"[A-Za-z0-9]+",
                text,
            )
        )

        score = 0

        if 8 <= word_count <= 30:
            score += 3

        if 45 <= len(text) <= 180:
            score += 2

        if ":" in text:
            score += 1

        if "-" in text:
            score += 1

        if re.search(
            r"\d",
            text,
        ):
            score += 1

        return score

    def _select_candidate_statements(
        self,
        selected_chunks,
        max_candidates=8,
    ):
        statements_by_source = {}

        for number, chunk in enumerate(
            selected_chunks,
            start=1,
        ):
            source_label = (
                f"Source {number}"
            )

            statements = (
                self._extract_statements(
                    source_label=(
                        source_label
                    ),
                    source_text=(
                        chunk[
                            "text"
                        ]
                    ),
                )
            )

            statements.sort(
                key=(
                    self._statement_score
                ),
                reverse=True,
            )

            statements_by_source[
                source_label
            ] = statements

        selected = []

        # First pass:
        # one strong statement per source.
        for source_label in (
            statements_by_source
        ):
            statements = (
                statements_by_source[
                    source_label
                ]
            )

            if statements:
                selected.append(
                    statements[0]
                )

            if (
                len(selected)
                >= max_candidates
            ):
                break

        # Second pass:
        # add another useful statement from
        # each source if more are needed.
        if (
            len(selected)
            < max_candidates
        ):
            for source_label in (
                statements_by_source
            ):
                statements = (
                    statements_by_source[
                        source_label
                    ]
                )

                if len(statements) >= 2:
                    selected.append(
                        statements[1]
                    )

                if (
                    len(selected)
                    >= max_candidates
                ):
                    break

        candidates = []

        for number, item in enumerate(
            selected,
            start=1,
        ):
            candidates.append(
                {
                    "candidate_id": (
                        f"C{number}"
                    ),
                    "source": (
                        item[
                            "source"
                        ]
                    ),
                    "text": (
                        item[
                            "text"
                        ]
                    ),
                }
            )

        return candidates

    def _resolve_answer_phrase(
        self,
        answer,
        statement,
    ):
        answer = (
            str(
                answer
            )
            .strip()
        )

        if not answer:
            return None

        if len(answer) > 80:
            return None

        # --------------------------------
        # First:
        # exact case-insensitive substring
        # --------------------------------

        exact_match = re.search(
            re.escape(
                answer
            ),
            statement,
            re.IGNORECASE,
        )

        if exact_match:
            resolved = (
                exact_match.group(0)
            )

        else:
            # --------------------------------
            # Fallback:
            # match same words while allowing
            # punctuation/spacing differences.
            # --------------------------------

            tokens = re.findall(
                r"[A-Za-z0-9]+"
                r"(?:-[A-Za-z0-9]+)*",
                answer,
            )

            if not tokens:
                return None

            pattern = (
                r"\b"
                + r"[\s,:;/()]+".join(
                    re.escape(
                        token
                    )
                    for token
                    in tokens
                )
                + r"\b"
            )

            flexible_match = re.search(
                pattern,
                statement,
                re.IGNORECASE,
            )

            if not flexible_match:
                return None

            resolved = (
                flexible_match.group(0)
            )

        normalized = (
            self._normalize_text(
                resolved
            )
        )

        generic_answers = {
            "the",
            "a",
            "an",
            "and",
            "or",
            "to",
            "of",
            "in",
            "for",
            "with",
            "use",
            "used",
        }

        if normalized in generic_answers:
            return None

        if len(normalized) < 2:
            return None

        return resolved

    def _clean_distractors(
        self,
        answer,
        distractors,
    ):
        normalized_answer = (
            self._normalize_text(
                answer
            )
        )

        cleaned = []

        for distractor in (
            distractors
        ):
            distractor = (
                str(
                    distractor
                )
                .strip()
            )

            if not distractor:
                continue

            normalized = (
                self._normalize_text(
                    distractor
                )
            )

            if (
                normalized
                == normalized_answer
            ):
                continue

            if normalized in [
                self._normalize_text(
                    existing
                )
                for existing
                in cleaned
            ]:
                continue

            cleaned.append(
                distractor
            )

        if len(cleaned) < 3:
            return None

        return cleaned[:3]

    def _build_question(
        self,
        statement,
        answer,
    ):
        pattern = re.compile(
            re.escape(
                answer
            ),
            re.IGNORECASE,
        )

        if not pattern.search(
            statement
        ):
            return None

        blanked = pattern.sub(
            "_____",
            statement,
            count=1,
        )

        return (
            "Complete the statement from "
            "the course material: "
            f"{blanked}"
        )

    def _build_options(
        self,
        answer,
        distractors,
        question_number,
    ):
        distractors = (
            self._clean_distractors(
                answer,
                distractors,
            )
        )

        if distractors is None:
            return None

        correct_position = (
            question_number % 4
        )

        values = (
            distractors.copy()
        )

        values.insert(
            correct_position,
            answer,
        )

        letters = [
            "A",
            "B",
            "C",
            "D",
        ]

        options = {}

        for letter, value in zip(
            letters,
            values,
        ):
            options[
                letter
            ] = value

        return {
            "options": options,
            "correct_answer": (
                letters[
                    correct_position
                ]
            ),
        }

    def _generate_facts(
        self,
        candidates,
        question_count,
    ):
        prompt_candidates = [
            {
                "id": (
                    item[
                        "candidate_id"
                    ]
                ),
                "statement": (
                    item[
                        "text"
                    ]
                ),
            }
            for item in candidates
        ]

        prompt = f"""
Create exactly {question_count} grounded
multiple-choice question facts.

You may ONLY use the exact candidate statements
provided below.

Return valid JSON only.

Use exactly:

{{
    "facts": [
        {{
            "candidate_id": "C1",
            "answer": "",
            "distractors": [
                "",
                "",
                ""
            ]
        }}
    ]
}}

Rules:

- Return exactly {question_count} facts.
- candidate_id must be one of the IDs provided.
- Use different candidate IDs.
- answer must be a meaningful phrase appearing
  inside that exact candidate statement.
- Copy the answer phrase from the statement.
- Do not invent or paraphrase the answer.
- Give exactly three distinct distractors.
- Distractors must not equal the correct answer.
- Prefer important course concepts, terminology,
  properties, values, or rules.
- Do not use outside knowledge for the answer.
- Keep distractors short.

CANDIDATES:

{json.dumps(prompt_candidates)}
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
                    "num_ctx": 4096,
                    "num_predict": 900,
                },
            )

            data = json.loads(
                response.message.content
            )

            return data.get(
                "facts",
                [],
            )

        except Exception:
            return []

    def generate(
        self,
        query,
        course_id=None,
        top_k=6,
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
                    "questions": [],
                    "formatted_qcm": None,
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
                    "questions": [],
                    "formatted_qcm": None,
                    "sources": [],
                    "error": (
                        "Could not determine "
                        "the course"
                    ),
                }

        question_count = (
            self._extract_question_count(
                query
            )
        )

        document_target = (
            self._detect_document_target(
                query
            )
        )

        # --------------------------------
        # Step 2A:
        # Explicit document
        # --------------------------------

        if document_target:
            document_chunks = (
                self._get_document_chunks(
                    course_id=(
                        selected_course_id
                    ),
                    target_fragment=(
                        document_target
                    ),
                )
            )

            if not document_chunks:
                return {
                    "success": False,
                    "course_id": (
                        selected_course_id
                    ),
                    "questions": [],
                    "formatted_qcm": None,
                    "sources": [],
                    "error": (
                        "Requested document "
                        "is not indexed"
                    ),
                }

            selected_chunks = (
                self
                ._select_representative_chunks(
                    document_chunks,
                    max_chunks=6,
                )
            )

        # --------------------------------
        # Step 2B:
        # General course QCM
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
                    "questions": [],
                    "formatted_qcm": None,
                    "sources": [],
                    "error": (
                        retrieval_result[
                            "error"
                        ]
                    ),
                }

            selected_chunks = (
                retrieval_result[
                    "results"
                ]
            )

        # --------------------------------
        # Step 3:
        # Build source list
        # --------------------------------

        sources = []

        for number, chunk in enumerate(
            selected_chunks,
            start=1,
        ):
            sources.append(
                {
                    "source": (
                        f"Source {number}"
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

        # --------------------------------
        # Step 4:
        # Python selects small candidate set
        # --------------------------------

        candidates = (
            self
            ._select_candidate_statements(
                selected_chunks,
                max_candidates=max(
                    question_count + 3,
                    8,
                ),
            )
        )

        if (
            len(candidates)
            < question_count
        ):
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "questions": [],
                "formatted_qcm": None,
                "sources": sources,
                "error": (
                    "Not enough usable course "
                    "statements for the requested "
                    "number of questions"
                ),
            }

        candidate_lookup = {
            item[
                "candidate_id"
            ]: item
            for item
            in candidates
        }

        # --------------------------------
        # Step 5:
        # One small LLM call
        # --------------------------------

        facts = (
            self._generate_facts(
                candidates=candidates,
                question_count=(
                    question_count
                ),
            )
        )

        # --------------------------------
        # Step 6:
        # Strict Python verification
        # --------------------------------

        valid_questions = []
        used_candidates = set()

        for fact in facts:
            if (
                len(valid_questions)
                >= question_count
            ):
                break

            candidate_id = (
                str(
                    fact.get(
                        "candidate_id",
                        "",
                    )
                )
                .strip()
            )

            if (
                candidate_id
                not in candidate_lookup
            ):
                continue

            if (
                candidate_id
                in used_candidates
            ):
                continue

            candidate = (
                candidate_lookup[
                    candidate_id
                ]
            )

            statement = (
                candidate[
                    "text"
                ]
            )

            proposed_answer = (
                fact.get(
                    "answer",
                    "",
                )
            )

            answer = (
                self._resolve_answer_phrase(
                    proposed_answer,
                    statement,
                )
            )

            if answer is None:
                continue

            distractors = (
                fact.get(
                    "distractors",
                    [],
                )
            )

            question = (
                self._build_question(
                    statement,
                    answer,
                )
            )

            if question is None:
                continue

            option_result = (
                self._build_options(
                    answer=answer,
                    distractors=(
                        distractors
                    ),
                    question_number=(
                        len(
                            valid_questions
                        )
                    ),
                )
            )

            if option_result is None:
                continue

            used_candidates.add(
                candidate_id
            )

            valid_questions.append(
                {
                    "question": question,
                    "options": (
                        option_result[
                            "options"
                        ]
                    ),
                    "correct_answer": (
                        option_result[
                            "correct_answer"
                        ]
                    ),
                    "explanation": (
                        "The correct answer "
                        "completes an exact "
                        "statement from the "
                        "course material."
                    ),
                    "source": (
                        candidate[
                            "source"
                        ]
                    ),
                    "evidence": (
                        statement
                    ),
                }
            )

        if not valid_questions:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "questions": [],
                "formatted_qcm": None,
                "sources": sources,
                "error": (
                    "The local model did not "
                    "return any facts that passed "
                    "Nova's grounding checks"
                ),
            }

        # --------------------------------
        # Step 7:
        # Format questions
        # --------------------------------

        formatted_lines = []

        for number, item in enumerate(
            valid_questions,
            start=1,
        ):
            options = (
                item[
                    "options"
                ]
            )

            formatted_lines.append(
                (
                    f"{number}. "
                    f"{item['question']}"
                )
            )

            formatted_lines.append(
                f"A. {options['A']}"
            )

            formatted_lines.append(
                f"B. {options['B']}"
            )

            formatted_lines.append(
                f"C. {options['C']}"
            )

            formatted_lines.append(
                f"D. {options['D']}"
            )

            formatted_lines.append(
                (
                    "Answer: "
                    f"{item['correct_answer']}"
                )
            )

            formatted_lines.append(
                (
                    "Explanation: "
                    f"{item['explanation']} "
                    f"[{item['source']}]"
                )
            )

            formatted_lines.append(
                ""
            )

        formatted_qcm = "\n".join(
            formatted_lines
        )

        success = (
            len(valid_questions)
            == question_count
        )

        if success:
            error = None

        else:
            error = (
                f"Generated "
                f"{len(valid_questions)} "
                f"fully grounded questions "
                f"out of "
                f"{question_count} requested"
            )

        return {
            "success": success,
            "course_id": (
                selected_course_id
            ),
            "questions": (
                valid_questions
            ),
            "formatted_qcm": (
                formatted_qcm
            ),
            "sources": sources,
            "error": error,
        }