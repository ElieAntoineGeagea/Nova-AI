import json
import re

from ollama import chat

from .homework_agent import HomeworkAgent
from .mock_exam_agent import MockExamAgent
from .qcm_agent import QCMAgent
from .rag_service import RAGService
from .summarizer_agent import SummarizerAgent


class NovaOrchestrator:
    def __init__(
        self,
        vector_store,
        model="qwen2.5vl:3b",
    ):
        self.model = model

        self.rag_service = RAGService(
            vector_store
        )

        self.homework_agent = HomeworkAgent(
            vector_store
        )

        self.summarizer_agent = SummarizerAgent(
            vector_store
        )

        self.qcm_agent = QCMAgent(
            vector_store
        )

        self.mock_exam_agent = MockExamAgent(
            vector_store
        )

    def _normalize_query(
        self,
        query,
    ):
        query = query.lower()

        query = re.sub(
            r"\s+",
            " ",
            query,
        )

        return query.strip()

    def _fast_classify_intent(
        self,
        query,
    ):
        query_lower = (
            self._normalize_query(
                query
            )
        )

        # --------------------------------
        # Mock exam
        # --------------------------------

        mock_exam_patterns = [
            "mock exam",
            "practice exam",
            "exam simulation",
            "simulate an exam",
            "create an exam",
            "generate an exam",
        ]

        if any(
            pattern in query_lower
            for pattern in mock_exam_patterns
        ):
            return {
                "success": True,
                "intent": "mock_exam",
                "confidence": 1.0,
                "reason": (
                    "Detected an explicit "
                    "mock-exam request."
                ),
                "method": "rules",
                "error": None,
            }

        # --------------------------------
        # QCM / MCQ / quiz
        # --------------------------------

        qcm_patterns = [
            "qcm",
            "mcq",
            "multiple choice",
            "multiple-choice",
            "quiz questions",
            "make me a quiz",
            "create a quiz",
            "generate a quiz",
            "quiz me",
        ]

        if any(
            pattern in query_lower
            for pattern in qcm_patterns
        ):
            return {
                "success": True,
                "intent": "qcm",
                "confidence": 1.0,
                "reason": (
                    "Detected an explicit "
                    "quiz or QCM request."
                ),
                "method": "rules",
                "error": None,
            }

        # --------------------------------
        # Summary
        # --------------------------------

        summary_patterns = [
            "summarize",
            "summarise",
            "summary of",
            "make a summary",
            "give me a summary",
            "resume lecture",
            "résume",
            "résumé",
        ]

        if any(
            pattern in query_lower
            for pattern in summary_patterns
        ):
            return {
                "success": True,
                "intent": "summary",
                "confidence": 1.0,
                "reason": (
                    "Detected an explicit "
                    "summary request."
                ),
                "method": "rules",
                "error": None,
            }

        # --------------------------------
        # Homework
        # --------------------------------

        homework_patterns = [
            "help me solve",
            "solve my homework",
            "solve this homework",
            "do my homework",
            "complete my homework",
            "help me with my homework",
            "help me with homework",
            "help me solve assignment",
            "help me solve the assignment",
            "help me with assignment",
            "help me with the assignment",
            "do my assignment",
            "complete my assignment",
            "solve assignment",
            "solve the assignment",
            "check my assignment",
            "check my homework",
            "help me solve exercise",
            "help me solve the exercise",
            "solve this exercise",
            "solve the exercise",
        ]

        if any(
            pattern in query_lower
            for pattern in homework_patterns
        ):
            return {
                "success": True,
                "intent": "homework",
                "confidence": 1.0,
                "reason": (
                    "Detected an explicit "
                    "homework-help request."
                ),
                "method": "rules",
                "error": None,
            }

        # --------------------------------
        # Most normal academic questions
        # are course Q&A.
        # --------------------------------

        question_starters = [
            "what ",
            "what's ",
            "what is ",
            "what are ",
            "why ",
            "how ",
            "when ",
            "where ",
            "which ",
            "who ",
            "explain ",
            "define ",
            "difference between ",
            "compare ",
            "tell me ",
        ]

        if any(
            query_lower.startswith(
                starter
            )
            for starter in question_starters
        ):
            return {
                "success": True,
                "intent": "course_qa",
                "confidence": 0.95,
                "reason": (
                    "Detected a standard "
                    "course question."
                ),
                "method": "rules",
                "error": None,
            }

        return None

    def _llm_classify_intent(
        self,
        query,
    ):
        prompt = f"""
You are the intent router for Nova AI,
a university study assistant.

Classify the student's request into exactly
one of these intents:

course_qa
homework
summary
qcm
mock_exam

Definitions:

course_qa:
The student asks a normal question about
course material or wants an explanation.

homework:
The student wants help solving, completing,
checking, or understanding an assignment,
exercise, project, or homework.

summary:
The student asks to summarize course material,
a lecture, assignment, or document.

qcm:
The student asks for multiple-choice questions,
MCQs, QCMs, quiz questions, or quiz practice.

mock_exam:
The student asks for a full practice exam,
mock exam, or exam simulation.

STUDENT REQUEST:

{query}

Return valid JSON only.

Use exactly:

{{
    "intent": "course_qa",
    "confidence": 0.0,
    "reason": ""
}}

Rules:

- intent must be one of the five allowed intents.
- confidence must be between 0 and 1.
- Keep the reason short.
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

            valid_intents = {
                "course_qa",
                "homework",
                "summary",
                "qcm",
                "mock_exam",
            }

            intent = data.get(
                "intent"
            )

            if (
                intent
                not in valid_intents
            ):
                return {
                    "success": False,
                    "intent": None,
                    "confidence": 0,
                    "reason": None,
                    "method": "llm",
                    "error": (
                        "Model returned "
                        "an invalid intent"
                    ),
                }

            return {
                "success": True,
                "intent": intent,
                "confidence": float(
                    data.get(
                        "confidence",
                        0,
                    )
                ),
                "reason": data.get(
                    "reason",
                    "",
                ),
                "method": "llm",
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "intent": None,
                "confidence": 0,
                "reason": None,
                "method": "llm",
                "error": str(
                    error
                ),
            }

    def classify_intent(
        self,
        query,
    ):
        fast_result = (
            self._fast_classify_intent(
                query
            )
        )

        if fast_result is not None:
            return fast_result

        return (
            self._llm_classify_intent(
                query
            )
        )

    def handle(
        self,
        query,
        course_id=None,
    ):
        intent_result = (
            self.classify_intent(
                query
            )
        )

        if not intent_result[
            "success"
        ]:
            return {
                "success": False,
                "intent": None,
                "intent_details": (
                    intent_result
                ),
                "result": None,
                "error": (
                    intent_result[
                        "error"
                    ]
                ),
            }

        intent = intent_result[
            "intent"
        ]

        # --------------------------------
        # Course Q&A
        # --------------------------------

        if intent == "course_qa":
            result = (
                self.rag_service.ask(
                    query=query,
                    course_id=course_id,
                )
            )

            return {
                "success": (
                    result[
                        "success"
                    ]
                ),
                "intent": intent,
                "intent_details": (
                    intent_result
                ),
                "result": result,
                "error": (
                    result[
                        "error"
                    ]
                ),
            }

        # --------------------------------
        # Homework
        # --------------------------------

        if intent == "homework":
            result = (
                self.homework_agent.help(
                    query=query,
                    course_id=course_id,
                )
            )

            return {
                "success": (
                    result[
                        "success"
                    ]
                ),
                "intent": intent,
                "intent_details": (
                    intent_result
                ),
                "result": result,
                "error": (
                    result[
                        "error"
                    ]
                ),
            }

        # --------------------------------
        # Summary
        # --------------------------------

        if intent == "summary":
            result = (
                self.summarizer_agent.summarize(
                    query=query,
                    course_id=course_id,
                )
            )

            return {
                "success": (
                    result[
                        "success"
                    ]
                ),
                "intent": intent,
                "intent_details": (
                    intent_result
                ),
                "result": result,
                "error": (
                    result[
                        "error"
                    ]
                ),
            }

        # --------------------------------
        # QCM
        # --------------------------------

        if intent == "qcm":
            result = (
                self.qcm_agent.generate(
                    query=query,
                    course_id=course_id,
                )
            )

            return {
                "success": (
                    result[
                        "success"
                    ]
                ),
                "intent": intent,
                "intent_details": (
                    intent_result
                ),
                "result": result,
                "error": (
                    result[
                        "error"
                    ]
                ),
            }

        # --------------------------------
        # Mock exam
        # --------------------------------

        if intent == "mock_exam":
            result = (
                self.mock_exam_agent.generate(
                    query=query,
                    course_id=course_id,
                )
            )

            return {
                "success": (
                    result[
                        "success"
                    ]
                ),
                "intent": intent,
                "intent_details": (
                    intent_result
                ),
                "result": result,
                "error": (
                    result[
                        "error"
                    ]
                ),
            }

        return {
            "success": False,
            "intent": intent,
            "intent_details": (
                intent_result
            ),
            "result": None,
            "error": (
                "No handler is available "
                "for this intent"
            ),
        }