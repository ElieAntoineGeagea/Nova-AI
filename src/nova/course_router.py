import json
import re

from ollama import chat

from .course_manager import CourseManager


class CourseRouter:
    def __init__(
        self,
        model="qwen2.5vl:3b",
    ):
        self.model = model
        self.course_manager = CourseManager()

    def route(self, query):
        courses = (
            self.course_manager.get_active_courses()
        )

        if not courses:
            return {
                "success": False,
                "course_id": None,
                "confidence": 0,
                "reason": None,
                "error": "No active courses found",
            }
        query_lower = query.lower()

        for course in courses:
            course_id = course["id"]
            course_name = course["name"]
            short_name = course.get(
                "short_name",
                "",
            )

            course_name_pattern = (
                r"(?<!\w)"
                + re.escape(course_name.lower())
                + r"(?!\w)"
            )

            if re.search(
                course_name_pattern,
                query_lower,
            ):
                return {
                    "success": True,
                    "course_id": course_id,
                    "confidence": 1.0,
                    "reason": (
                        "The course name is explicitly "
                        "mentioned in the question."
                    ),
                    "error": None,
                }

            if short_name:
                short_name_pattern = (
                    r"(?<!\w)"
                    + re.escape(short_name.lower())
                    + r"(?!\w)"
                )

                if re.search(
                    short_name_pattern,
                    query_lower,
                ):
                    return {
                        "success": True,
                        "course_id": course_id,
                        "confidence": 1.0,
                        "reason": (
                            "The course short name is explicitly "
                            "mentioned in the question."
                        ),
                        "error": None,
                    }

        course_lines = []

        valid_course_ids = set()

        for course in courses:
            course_id = course["id"]
            course_name = course["name"]
            short_name = course.get(
                "short_name",
                "",
            )

            valid_course_ids.add(
                course_id
            )

            course_lines.append(
                (
                    f"- ID: {course_id}\n"
                    f"  Name: {course_name}\n"
                    f"  Short name: {short_name}"
                )
            )

        available_courses = "\n".join(
            course_lines
        )

        prompt = f"""
You are the course router for Nova AI.

Your job is to determine which university course
the student's question belongs to.

AVAILABLE COURSES:

{available_courses}

STUDENT QUESTION:

{query}

Return valid JSON only.

Use exactly this structure:

{{
    "course_id": null,
    "confidence": 0.0,
    "reason": ""
}}

Rules:

- course_id must be one of the provided course IDs.
- If the question clearly belongs to a course,
  select that course.
- If the question is ambiguous or cannot be assigned
  reliably, use null.
- confidence must be between 0 and 1.
- Keep the reason short.
- Do not invent courses.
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

            course_id = data.get(
                "course_id"
            )

            confidence = float(
                data.get(
                    "confidence",
                    0,
                )
            )

            reason = data.get(
                "reason",
                "",
            )

            if course_id is not None:
                if course_id not in valid_course_ids:
                    return {
                        "success": False,
                        "course_id": None,
                        "confidence": 0,
                        "reason": reason,
                        "error": (
                            "Model returned an "
                            "invalid course ID"
                        ),
                    }

            return {
                "success": True,
                "course_id": course_id,
                "confidence": confidence,
                "reason": reason,
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "course_id": None,
                "confidence": 0,
                "reason": None,
                "error": str(error),
            }