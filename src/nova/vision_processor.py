import json
from pathlib import Path

from ollama import chat
from pydantic import BaseModel, Field


class SlideExtraction(BaseModel):
    title: str | None = None

    body_text: list[str] = Field(
        default_factory=list
    )

    code: str | None = None

    instructional_visual: str | None = None


class VisionProcessor:
    def __init__(self, model="qwen2.5vl:3b"):
        self.model = model

    def analyze_slide(self, image_path):
        image_path = Path(image_path)

        if not image_path.exists():
            return {
                "success": False,
                "data": None,
                "error": "Image file not found",
            }

        prompt = """
Extract this university lecture slide for a knowledge base.

Use ONLY information visibly present in the image.

Return valid JSON only.

Use exactly this structure:

{
  "title": null,
  "body_text": [],
  "code": null,
  "instructional_visual": null
}

Rules:

- title:
  Exact instructional slide title.
  Use null if none exists.

- body_text:
  Only meaningful instructional text.
  Do not include professor names, course names, footers,
  page numbers, logos, or decorative text.

- code:
  Only actual programming code, CSS, HTML,
  commands, or syntax.
  Use null if there is no code.

- instructional_visual:
  Only diagrams, arrows, axes, labeled boxes,
  comparisons, or visual relationships that teach something.
  Ignore decorative design elements.
  Use null if none exists.

Do not explain.
Do not summarize.
Do not use outside knowledge.
Do not infer missing information.
"""

        try:
            response = chat(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [str(image_path)],
                    }
                ],
                format="json",
                options={
                    "temperature": 0
                },
            )

            raw_data = json.loads(
                response.message.content
            )

            extraction = SlideExtraction.model_validate(
                raw_data
            )

            return {
                "success": True,
                "data": extraction.model_dump(),
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "data": None,
                "error": str(error),
            }