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
            statement = part.strip()

            statement = statement.lstrip(
                "•-* "
            ).strip()

            if not statement:
                continue

            normalized = (
                self._normalize_text(
                    statement
                )
            )

            if normalized in ignored_headings:
                continue

            if len(statement) < 25:
                continue

            if len(statement) > 300:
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
                    "text": (
                        statement
                    ),
                }
            )

        return statements

    def _answer_is_valid(
        self,
        answer,
        statement,
    ):
        if not answer:
            return False

        answer = answer.strip()

        if len(answer) < 2:
            return False

        if len(answer) > 80:
            return False

        normalized_answer = (
            self._normalize_text(
                answer
            )
        )

        normalized_statement = (
            self._normalize_text(
                statement
            )
        )

        if (
            normalized_answer
            not in normalized_statement
        ):
            return False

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

        if normalized_answer in generic_answers:
            return False

        return True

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

        for distractor in distractors:
            distractor = (
                str(distractor)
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

            existing = [
                self._normalize_text(
                    item
                )
                for item in cleaned
            ]

            if normalized in existing:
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
            re.escape(answer),
            re.IGNORECASE,
        )

        if not pattern.search(
            statement
        ):
            return None

        blanked_statement = (
            pattern.sub(
                "_____",
                statement,
                count=1,
            )
        )

        return (
            "Complete the statement from the "
            f"course material: {blanked_statement}"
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

        values = distractors.copy()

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
            options[letter] = value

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
        statements,
        requested_count,
    ):
        statement_data = [
            {
                "statement_id": (
                    item[
                        "statement_id"
                    ]
                ),
                "text": (
                    item["text"]
                ),
            }
            for item in statements
        ]

        prompt = f"""
You are creating grounded QCM facts for Nova AI.

Below are EXACT statements extracted directly
from university course material.

Choose up to {requested_count} useful statements
and identify a meaningful answer phrase inside
each statement.

Return valid JSON only.

Use exactly:

{{
    "facts": [
        {{
            "statement_id": "",
            "answer": "",
            "distractors": [
                "",
                "",
                ""
            ]
        }}
    ]
}}

STRICT RULES:

- Use ONLY the statements provided.
- Do not rewrite the statement.
- Do not invent facts.
- statement_id must exactly match one provided ID.
- answer must appear EXACTLY inside that statement.
- Choose a meaningful answer phrase.
- Do not choose generic words like "the", "use",
  "and", "of", or "to".
- Prefer important concepts, requirements,
  technologies, numbers, or terminology.
- Provide exactly three distinct distractors.
- Distractors must not equal the answer.
- Do not infer requirements not explicitly stated.
- Do not turn examples into minimum requirements.
- Each fact should test a different idea.

STATEMENTS:

{json.dumps(statement_data, indent=2)}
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
                    "temperature": 0.1,
                    "num_ctx": 8192,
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
        top_k=8,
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

            if not routing_result[
                "success"
            ]:
                return {
                    "success": False,
                    "course_id": None,
                    "questions": [],
                    "formatted_qcm": None,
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

        # -----------------------------
        # Step 2: Retrieve material
        # -----------------------------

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
                "error": retrieval_result[
                    "error"
                ],
            }

        sources = []
        all_statements = []

        # -----------------------------
        # Step 3: Extract exact statements
        # -----------------------------

        for number, chunk in enumerate(
            retrieval_result["results"],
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

            source_statements = (
                self._extract_statements(
                    source_label=(
                        source_label
                    ),
                    source_text=(
                        chunk["text"]
                    ),
                )
            )

            all_statements.extend(
                source_statements
            )

        if not all_statements:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "questions": [],
                "formatted_qcm": None,
                "sources": sources,
                "error": (
                    "No usable source "
                    "statements found"
                ),
            }

        statement_lookup = {
            statement[
                "statement_id"
            ]: statement
            for statement
            in all_statements
        }

        # -----------------------------
        # Step 4: Ask model to select facts
        # -----------------------------

        candidate_facts = (
            self._generate_facts(
                statements=(
                    all_statements
                ),
                requested_count=min(
                    question_count + 8,
                    20,
                ),
            )
        )

        # -----------------------------
        # Step 5: Validate facts in Python
        # -----------------------------

        valid_questions = []
        seen_statements = set()

        for fact in candidate_facts:
            if (
                len(valid_questions)
                >= question_count
            ):
                break

            statement_id = (
                fact.get(
                    "statement_id",
                    "",
                )
                .strip()
            )

            answer = (
                fact.get(
                    "answer",
                    "",
                )
                .strip()
            )

            distractors = (
                fact.get(
                    "distractors",
                    [],
                )
            )

            if (
                statement_id
                not in statement_lookup
            ):
                continue

            if (
                statement_id
                in seen_statements
            ):
                continue

            statement_data = (
                statement_lookup[
                    statement_id
                ]
            )

            statement = (
                statement_data[
                    "text"
                ]
            )

            if not self._answer_is_valid(
                answer,
                statement,
            ):
                continue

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
                    distractors=distractors,
                    question_number=(
                        len(
                            valid_questions
                        )
                    ),
                )
            )

            if option_result is None:
                continue

            seen_statements.add(
                statement_id
            )

            valid_questions.append(
                {
                    "question": (
                        question
                    ),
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
                        "completes the exact "
                        "statement from the "
                        "course material."
                    ),
                    "source": (
                        statement_data[
                            "source"
                        ]
                    ),
                    "evidence": (
                        statement
                    ),
                }
            )

        # -----------------------------
        # Step 6: Format QCM
        # -----------------------------

        formatted_lines = []

        for number, item in enumerate(
            valid_questions,
            start=1,
        ):
            options = item[
                "options"
            ]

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
                    f"Answer: "
                    f"{item['correct_answer']}"
                )
            )

            formatted_lines.append(
                (
                    f"Explanation: "
                    f"{item['explanation']} "
                    f"[{item['source']}]"
                )
            )

            formatted_lines.append(
                ""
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
                    "Could not generate any "
                    "fully grounded QCM questions"
                ),
            }

        formatted_qcm = "\n".join(
            formatted_lines
        )

        if (
            len(valid_questions)
            < question_count
        ):
            success = False

            error_message = (
                f"Generated "
                f"{len(valid_questions)} "
                f"fully grounded questions "
                f"out of "
                f"{question_count} requested"
            )

        else:
            success = True
            error_message = None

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
            "error": error_message,
        }