from pathlib import Path

import yaml


class MetadataManager:
    def __init__(self):
        project_root = Path(__file__).resolve().parents[2]

        self.processed_data_root = (
            project_root / "data" / "processed"
        )

    def get_course_metadata_path(self, course_id):
        return self.processed_data_root / course_id

    def load_source_inventory(self, course_id):
        metadata_path = self.get_course_metadata_path(course_id)
        inventory_file = metadata_path / "source-inventory.yaml"

        if not inventory_file.exists():
            return None

        with open(inventory_file, "r", encoding="utf-8") as file:
            return yaml.safe_load(file)

    def load_course_profile(self, course_id):
        metadata_path = self.get_course_metadata_path(course_id)
        profile_file = metadata_path / "course-profile.yaml"

        if not profile_file.exists():
            return None

        with open(profile_file, "r", encoding="utf-8") as file:
            return yaml.safe_load(file)

    def get_sources(self, course_id):
        inventory = self.load_source_inventory(course_id)

        if not inventory:
            return []

        return inventory.get("documents", [])