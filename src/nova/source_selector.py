class SourceSelector:
    def __init__(self, metadata_manager):
        self.metadata_manager = metadata_manager

    def get_sources_by_type(self, course_id, document_type):
        sources = self.metadata_manager.get_sources(course_id)

        matching_sources = []

        for source in sources:
            if source.get("document_type") == document_type:
                matching_sources.append(source)

        return matching_sources

    def find_assignment(self, course_id, assignment_number):
        sources = self.metadata_manager.get_sources(course_id)

        for source in sources:
            if (
                source.get("document_type") == "assignment"
                and source.get("assignment_number") == assignment_number
            ):
                return source

        return None

    def find_lecture(self, course_id, lecture_number):
        sources = self.metadata_manager.get_sources(course_id)

        for source in sources:
            if (
                source.get("document_type") == "lecture"
                and source.get("lecture_number") == lecture_number
            ):
                return source

        return None

    def search_sources(self, course_id, query):
        sources = self.metadata_manager.get_sources(course_id)

        query = query.strip().lower()

        matching_sources = []

        for source in sources:
            title = str(source.get("title", "")).lower()
            topic = str(source.get("topic", "")).lower()
            filename = str(source.get("original_filename", "")).lower()

            tags = source.get("tags", [])
            tags_text = " ".join(tags).lower()

            searchable_text = " ".join(
                [
                    title,
                    topic,
                    filename,
                    tags_text,
                ]
            )

            if query in searchable_text:
                matching_sources.append(source)

        return matching_sources