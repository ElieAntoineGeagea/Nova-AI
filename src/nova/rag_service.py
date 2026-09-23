from .answer_generator import AnswerGenerator
from .course_router import CourseRouter
from .retrieval_manager import RetrievalManager


class RAGService:
    def __init__(
        self,
        vector_store,
    ):
        self.vector_store = vector_store

        self.course_router = CourseRouter()
        self.retrieval_manager = RetrievalManager()
        self.answer_generator = AnswerGenerator()

    def ask(
        self,
        query,
        top_k=3,
        course_id=None,
    ):
        selected_course_id = course_id
        routing_result = None

        # Step 1: Determine the course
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
                    "routing": routing_result,
                    "retrieval": None,
                    "answer": None,
                    "sources": [],
                    "error": routing_result["error"],
                }

            selected_course_id = (
                routing_result["course_id"]
            )

            if selected_course_id is None:
                return {
                    "success": False,
                    "course_id": None,
                    "routing": routing_result,
                    "retrieval": None,
                    "answer": None,
                    "sources": [],
                    "error": (
                        "Could not determine "
                        "the course for this question"
                    ),
                }

        # Step 2: Retrieve relevant chunks
        retrieval_result = (
            self.retrieval_manager.search_store(
                query=query,
                vector_store=self.vector_store,
                top_k=top_k,
                course_id=selected_course_id,
            )
        )

        if not retrieval_result["success"]:
            return {
                "success": False,
                "course_id": selected_course_id,
                "routing": routing_result,
                "retrieval": retrieval_result,
                "answer": None,
                "sources": [],
                "error": retrieval_result["error"],
            }

        # Step 3: Generate grounded answer
        answer_result = (
            self.answer_generator.generate_answer(
                query=query,
                retrieved_chunks=(
                    retrieval_result["results"]
                ),
            )
        )

        if not answer_result["success"]:
            return {
                "success": False,
                "course_id": selected_course_id,
                "routing": routing_result,
                "retrieval": retrieval_result,
                "answer": None,
                "sources": answer_result["sources"],
                "error": answer_result["error"],
            }

        return {
            "success": True,
            "course_id": selected_course_id,
            "routing": routing_result,
            "retrieval": retrieval_result,
            "answer": answer_result["answer"],
            "sources": answer_result["sources"],
            "error": None,
        }