from pathlib import Path

import yaml


class CourseManager:
    def __init__(self):
        project_root = Path(__file__).resolve().parents[2]
        self.courses_file = project_root / "config" / "courses.yaml"
        self.courses = self._load_courses()

    def _load_courses(self):
        with open(self.courses_file, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

        return data.get("courses", [])

    def get_active_courses(self):
        active_courses = []

        for course in self.courses:
            if course.get("active", False):
                active_courses.append(course)

        return active_courses

    def find_course(self, query):
        query = query.strip().lower()

        for course in self.courses:
            course_id = course["id"].lower()
            course_name = course["name"].lower()
            short_name = course["short_name"].lower()

            if query == course_id:
                return course

            if query == course_name:
                return course

            if query == short_name:
                return course

        return None