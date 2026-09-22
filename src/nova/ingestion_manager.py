from .chunk_manager import ChunkManager
from .document_processor import DocumentProcessor
from .embedding_manager import EmbeddingManager


class IngestionManager:
    def __init__(self, vector_store):
        self.vector_store = vector_store

        self.document_processor = DocumentProcessor()
        self.chunk_manager = ChunkManager()
        self.embedding_manager = EmbeddingManager()

    def ingest_pdf(
        self,
        file_path,
        document_id,
        rendered_output_directory,
        course_id=None,
        max_pages=None,
    ):
        # Step 1: Read the PDF
        processing_result = (
            self.document_processor.process_pdf(
                file_path=file_path,
                rendered_output_directory=(
                    rendered_output_directory
                ),
                max_pages=max_pages,
            )
        )

        if not processing_result["success"]:
            return {
                "success": False,
                "method": None,
                "chunks_created": 0,
                "chunks_embedded": 0,
                "chunks_saved": 0,
                "embedding_failures": 0,
                "error": processing_result["error"],
            }

        # Step 2: Convert pages into chunks
        chunks = self.chunk_manager.chunk_pages(
            pages=processing_result["pages"],
            document_id=document_id,
            course_id=course_id,
        )

        if not chunks:
            return {
                "success": False,
                "method": processing_result["method"],
                "chunks_created": 0,
                "chunks_embedded": 0,
                "chunks_saved": 0,
                "embedding_failures": 0,
                "error": "No chunks were created",
            }

        # Step 3: Create embeddings
        embedded_chunks = (
            self.embedding_manager.embed_chunks(
                chunks
            )
        )

        successful_chunks = []
        embedding_failures = 0

        for chunk in embedded_chunks:
            if chunk["embedding_success"]:
                successful_chunks.append(chunk)
            else:
                embedding_failures += 1

        if not successful_chunks:
            return {
                "success": False,
                "method": processing_result["method"],
                "chunks_created": len(chunks),
                "chunks_embedded": 0,
                "chunks_saved": 0,
                "embedding_failures": (
                    embedding_failures
                ),
                "error": (
                    "No chunks were embedded "
                    "successfully"
                ),
            }

        # Step 4: Save embeddings
        save_result = self.vector_store.save_chunks(
            successful_chunks
        )

        return {
            "success": save_result["failed"] == 0,
            "method": processing_result["method"],
            "chunks_created": len(chunks),
            "chunks_embedded": len(
                successful_chunks
            ),
            "chunks_saved": save_result["saved"],
            "embedding_failures": (
                embedding_failures
            ),
            "error": (
                None
                if save_result["failed"] == 0
                else "Some chunks could not be saved"
            ),
        }