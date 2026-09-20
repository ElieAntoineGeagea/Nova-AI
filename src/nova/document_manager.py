from pathlib import Path

import yaml


class DocumentManager:
    def __init__(self):
        project_root = Path(__file__).resolve().parents[2]

        self.project_root = project_root
        self.document_types_file = (
            project_root / "config" / "document-types.yaml"
        )

        self.courses_data_root = (
            project_root / "data" / "raw" / "courses"
        )

        self.document_types = self._load_document_types()

    def _load_document_types(self):
        with open(
            self.document_types_file,
            "r",
            encoding="utf-8"
        ) as file:
            data = yaml.safe_load(file)

        return data.get("document_types", [])

    def get_document_types(self):
        return self.document_types

    def get_course_path(self, course_id):
        return self.courses_data_root / course_id

    def get_course_files(self, course_id):
        course_path = self.get_course_path(course_id)

        if not course_path.exists():
            return []

        files = []

        for path in course_path.rglob("*"):
            if path.is_file():
                files.append(path)

        return files