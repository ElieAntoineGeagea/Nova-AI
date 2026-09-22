from math import sqrt

from .embedding_manager import EmbeddingManager


class RetrievalManager:
    def __init__(self):
        self.embedding_manager = EmbeddingManager()

    def cosine_similarity(
        self,
        vector_a,
        vector_b,
    ):
        dot_product = sum(
            a * b
            for a, b in zip(
                vector_a,
                vector_b,
            )
        )

        magnitude_a = sqrt(
            sum(
                value * value
                for value in vector_a
            )
        )

        magnitude_b = sqrt(
            sum(
                value * value
                for value in vector_b
            )
        )

        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0

        return (
            dot_product
            / (magnitude_a * magnitude_b)
        )

    def search(
        self,
        query,
        embedded_chunks,
        top_k=3,
    ):
        query_result = (
            self.embedding_manager.embed_text(
                query
            )
        )

        if not query_result["success"]:
            return {
                "success": False,
                "results": [],
                "error": query_result["error"],
            }

        query_embedding = (
            query_result["embedding"]
        )

        scored_chunks = []

        for chunk in embedded_chunks:
            chunk_embedding = chunk.get(
                "embedding"
            )

            if not chunk_embedding:
                continue

            score = self.cosine_similarity(
                query_embedding,
                chunk_embedding,
            )

            result = chunk.copy()
            result["similarity_score"] = score

            scored_chunks.append(result)

        scored_chunks.sort(
            key=lambda item: item[
                "similarity_score"
            ],
            reverse=True,
        )

        return {
            "success": True,
            "results": scored_chunks[:top_k],
            "error": None,
        }
    def search_store(
        self,
        query,
        vector_store,
        top_k=3,
        course_id=None,
    ):
        if course_id:
            stored_chunks = (
                vector_store.get_chunks_by_course(
                    course_id
                )
            )
        else:
            stored_chunks = (
                vector_store.get_all_chunks()
            )

        if not stored_chunks:
            if course_id:
                error_message = (
                    f"No chunks found for course: "
                    f"{course_id}"
                )
            else:
                error_message = (
                    "Vector store is empty"
                )

            return {
                "success": False,
                "results": [],
                "error": error_message,
            }

        return self.search(
            query=query,
            embedded_chunks=stored_chunks,
            top_k=top_k,
        )