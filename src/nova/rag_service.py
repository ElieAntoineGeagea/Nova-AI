import re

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

    def _detect_document_target(
        self,
        query,
    ):
        query_lower = query.lower()

        # -----------------------------
        # Assignment
        # -----------------------------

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

        # -----------------------------
        # Lecture
        # -----------------------------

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

        # -----------------------------
        # Syllabus
        # -----------------------------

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
                chunk.get(
                    "chunk_id",
                    "",
                ),
            )
        )

        return document_chunks

    def ask(
        self,
        query,
        top_k=3,
        course_id=None,
    ):
        selected_course_id = (
            course_id
        )

        routing_result = None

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
                    "routing": (
                        routing_result
                    ),
                    "retrieval": None,
                    "answer": None,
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
                    "routing": (
                        routing_result
                    ),
                    "retrieval": None,
                    "answer": None,
                    "sources": [],
                    "error": (
                        "Could not determine "
                        "the course for this "
                        "question"
                    ),
                }

        # -----------------------------
        # Step 2: Detect explicit document
        # -----------------------------

        target_fragment = (
            self._detect_document_target(
                query
            )
        )

        # -----------------------------
        # Step 3A:
        # Explicit document targeting
        # -----------------------------

        if target_fragment:
            target_chunks = (
                self._get_document_chunks(
                    course_id=(
                        selected_course_id
                    ),
                    target_fragment=(
                        target_fragment
                    ),
                )
            )

            if not target_chunks:
                return {
                    "success": False,
                    "course_id": (
                        selected_course_id
                    ),
                    "routing": (
                        routing_result
                    ),
                    "retrieval": None,
                    "answer": None,
                    "sources": [],
                    "error": (
                        "The requested document "
                        "is not indexed for this "
                        "course"
                    ),
                }

            # --------------------------------
            # Instead of sending the entire
            # document to the answer model,
            # rank chunks from this document
            # semantically.
            # --------------------------------

            document_top_k = max(
                top_k,
                5,
            )

            semantic_result = (
                self.retrieval_manager.search(
                    query=query,
                    embedded_chunks=(
                        target_chunks
                    ),
                    top_k=(
                        document_top_k
                    ),
                )
            )

            if not semantic_result[
                "success"
            ]:
                return {
                    "success": False,
                    "course_id": (
                        selected_course_id
                    ),
                    "routing": (
                        routing_result
                    ),
                    "retrieval": (
                        semantic_result
                    ),
                    "answer": None,
                    "sources": [],
                    "error": (
                        semantic_result[
                            "error"
                        ]
                    ),
                }

            retrieval_result = {
                "success": True,
                "results": (
                    semantic_result[
                        "results"
                    ]
                ),
                "method": (
                    "document_semantic"
                ),
                "target": (
                    target_fragment
                ),
                "available_chunks": (
                    len(
                        target_chunks
                    )
                ),
                "selected_chunks": (
                    len(
                        semantic_result[
                            "results"
                        ]
                    )
                ),
                "error": None,
            }

        # -----------------------------
        # Step 3B:
        # Normal semantic retrieval
        # -----------------------------

        else:
            retrieval_result = (
                self.retrieval_manager
                .search_store(
                    query=query,
                    vector_store=(
                        self.vector_store
                    ),
                    top_k=top_k,
                    course_id=(
                        selected_course_id
                    ),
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
                    "routing": (
                        routing_result
                    ),
                    "retrieval": (
                        retrieval_result
                    ),
                    "answer": None,
                    "sources": [],
                    "error": (
                        retrieval_result[
                            "error"
                        ]
                    ),
                }

        # -----------------------------
        # Step 4:
        # Generate grounded answer
        # -----------------------------

        answer_result = (
            self.answer_generator
            .generate_answer(
                query=query,
                retrieved_chunks=(
                    retrieval_result[
                        "results"
                    ]
                ),
            )
        )

        if not answer_result[
            "success"
        ]:
            return {
                "success": False,
                "course_id": (
                    selected_course_id
                ),
                "routing": (
                    routing_result
                ),
                "retrieval": (
                    retrieval_result
                ),
                "answer": None,
                "sources": (
                    answer_result[
                        "sources"
                    ]
                ),
                "error": (
                    answer_result[
                        "error"
                    ]
                ),
            }

        return {
            "success": True,
            "course_id": (
                selected_course_id
            ),
            "routing": (
                routing_result
            ),
            "retrieval": (
                retrieval_result
            ),
            "answer": (
                answer_result[
                    "answer"
                ]
            ),
            "sources": (
                answer_result[
                    "sources"
                ]
            ),
            "error": None,
        }