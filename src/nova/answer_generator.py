import json

from ollama import chat


class AnswerGenerator:
    def __init__(self, model="qwen2.5vl:3b"):
        self.model = model

    def generate_answer(
        self,
        query,
        retrieved_chunks,
    ):
        if not retrieved_chunks:
            return {
                "success": False,
                "answer": None,
                "sources": [],
                "error": "No retrieved context provided",
            }

        context_parts = []
        sources = []

        for number, chunk in enumerate(
            retrieved_chunks,
            start=1,
        ):
            source_label = f"Source {number}"

            context_parts.append(
                f"[{source_label}]\n"
                f"Document: {chunk['document_id']}\n"
                f"Page: {chunk['page_number']}\n"
                f"Content:\n{chunk['text']}"
            )

            sources.append(
                {
                    "source": source_label,
                    "document_id": chunk["document_id"],
                    "page_number": chunk["page_number"],
                    "chunk_id": chunk["chunk_id"],
                }
            )

        context = "\n\n".join(context_parts)

        valid_source_labels = {
            source["source"]
            for source in sources
        }

        prompt = f"""
You are Nova AI, a university study assistant.

Answer the student's question using ONLY the
course material provided below.

Return VALID JSON ONLY.

Use exactly this structure:

{{
    "insufficient_context": false,
    "claims": [
        {{
            "text": "A factual answer sentence.",
            "sources": ["Source 1"]
        }}
    ]
}}

Rules:

- Do not use outside knowledge.
- Do not invent information.
- Every factual claim must have at least one source.
- Only use source labels that appear in the material.
- A source may only be cited if it actually supports the claim.
- Keep the answer clear and concise.
- Include every distinct piece of information from the
  provided material that directly answers the student's
  question.
- Do not omit a relevant requirement just because another
  requirement already answers part of the question.
- Use a separate claim for each distinct requirement when
  appropriate.
- If the material does not contain enough information,
  set "insufficient_context" to true and return an empty
  claims list.

COURSE MATERIAL:

{context}

STUDENT QUESTION:

{query}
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

            if data.get("insufficient_context"):
                return {
                    "success": True,
                    "answer": (
                        "The available course material "
                        "does not contain enough information."
                    ),
                    "sources": sources,
                    "error": None,
                }

            claims = data.get("claims", [])

            answer_lines = []

            for claim in claims:
                text = claim.get(
                    "text",
                    "",
                ).strip()

                claim_sources = claim.get(
                    "sources",
                    [],
                )

                valid_claim_sources = [
                    label
                    for label in claim_sources
                    if label in valid_source_labels
                ]

                if not text:
                    continue

                if not valid_claim_sources:
                    raise ValueError(
                        "Generated claim has no valid source"
                    )

                citations = " ".join(
                    f"[{label}]"
                    for label in valid_claim_sources
                )

                answer_lines.append(
                    f"- {text} {citations}"
                )

            if not answer_lines:
                raise ValueError(
                    "No valid answer claims generated"
                )

            answer = "\n".join(
                answer_lines
            )

            return {
                "success": True,
                "answer": answer,
                "sources": sources,
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "answer": None,
                "sources": sources,
                "error": str(error),
            }