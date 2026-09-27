import json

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

    def classify_intent(self, query):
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

            if intent not in valid_intents:
                return {
                    "success": False,
                    "intent": None,
                    "confidence": 0,
                    "reason": None,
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
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "intent": None,
                "confidence": 0,
                "reason": None,
                "error": str(error),
            }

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

        if not intent_result["success"]:
            return {
                "success": False,
                "intent": None,
                "intent_details": intent_result,
                "result": None,
                "error": intent_result["error"],
            }

        intent = intent_result["intent"]

        if intent == "course_qa":
            result = self.rag_service.ask(
                query=query,
                course_id=course_id,
            )

            return {
                "success": result["success"],
                "intent": intent,
                "intent_details": intent_result,
                "result": result,
                "error": result["error"],
            }

        if intent == "homework":
            result = self.homework_agent.help(
                query=query,
                course_id=course_id,
            )

            return {
                "success": result["success"],
                "intent": intent,
                "intent_details": intent_result,
                "result": result,
                "error": result["error"],
            }

        if intent == "summary":
            result = (
                self.summarizer_agent.summarize(
                    query=query,
                    course_id=course_id,
                )
            )

            return {
                "success": result["success"],
                "intent": intent,
                "intent_details": intent_result,
                "result": result,
                "error": result["error"],
            }

        if intent == "qcm":
            result = self.qcm_agent.generate(
                query=query,
                course_id=course_id,
            )

            return {
                "success": result["success"],
                "intent": intent,
                "intent_details": intent_result,
                "result": result,
                "error": result["error"],
            }

        if intent == "mock_exam":
            result = (
                self.mock_exam_agent.generate(
                    query=query,
                    course_id=course_id,
                )
            )

            return {
                "success": result["success"],
                "intent": intent,
                "intent_details": intent_result,
                "result": result,
                "error": result["error"],
            }

        return {
            "success": False,
            "intent": intent,
            "intent_details": intent_result,
            "result": None,
            "error": (
                "No handler is available "
                "for this intent"
            ),
        }