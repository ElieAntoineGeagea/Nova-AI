from ollama import embed


class EmbeddingManager:
    def __init__(self, model="embeddinggemma"):
        self.model = model

    def embed_text(self, text):
        text = text.strip()

        if not text:
            return {
                "success": False,
                "embedding": None,
                "error": "Text is empty",
            }

        try:
            response = embed(
                model=self.model,
                input=text,
            )

            embedding = response.embeddings[0]

            return {
                "success": True,
                "embedding": embedding,
                "dimensions": len(embedding),
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "embedding": None,
                "dimensions": 0,
                "error": str(error),
            }

    def embed_chunks(self, chunks):
        embedded_chunks = []

        for chunk in chunks:
            result = self.embed_text(
                chunk["text"]
            )

            embedded_chunk = chunk.copy()

            embedded_chunk["embedding"] = (
                result["embedding"]
            )

            embedded_chunk["embedding_success"] = (
                result["success"]
            )

            embedded_chunk["embedding_error"] = (
                result["error"]
            )

            embedded_chunks.append(
                embedded_chunk
            )

        return embedded_chunks