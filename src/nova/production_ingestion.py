import re
from pathlib import Path

from .app_config import (
    COURSES_ROOT,
    RENDERED_ROOT,
)
from .course_manager import CourseManager
from .ingestion_manager import IngestionManager


class ProductionIngestion:
    def __init__(
        self,
        vector_store,
    ):
        self.vector_store = vector_store

        self.course_manager = (
            CourseManager()
        )

        self.ingestion_manager = (
            IngestionManager(
                vector_store
            )
        )

    def _slugify(
        self,
        text,
    ):
        text = text.lower()

        text = re.sub(
            r"[^a-z0-9]+",
            "-",
            text,
        )

        return text.strip("-")

    def _extract_number(
        self,
        filename,
    ):
        match = re.search(
            r"(\d+)",
            filename,
        )

        if not match:
            return None

        return int(
            match.group(1)
        )

    def _build_document_id(
        self,
        course_id,
        file_path,
    ):
        file_path = Path(
            file_path
        )

        document_type = (
            file_path.parent.name
        )

        stem = file_path.stem

        stem_lower = (
            stem.lower()
        )

        number = (
            self._extract_number(
                stem
            )
        )

        # -----------------------------
        # Syllabus
        # -----------------------------

        if "syllabus" in stem_lower:
            return (
                f"{course_id}-syllabus"
            )

        # -----------------------------
        # Numbered documents
        # -----------------------------

        type_names = {
            "lectures": "lecture",
            "assignments": "assignment",
            "labs": "lab",
            "projects": "project",
            "past-exams": "past-exam",
        }

        if (
            document_type
            in type_names
            and number is not None
        ):
            short_type = (
                type_names[
                    document_type
                ]
            )

            return (
                f"{course_id}-"
                f"{short_type}-"
                f"{number:02d}"
            )

        # -----------------------------
        # Other documents
        # -----------------------------

        clean_stem = (
            self._slugify(
                stem
            )
        )

        clean_type = (
            self._slugify(
                document_type
            )
        )

        return (
            f"{course_id}-"
            f"{clean_type}-"
            f"{clean_stem}"
        )

    def discover_documents(
        self,
    ):
        documents = []

        courses = (
            self.course_manager
            .get_active_courses()
        )

        for course in courses:
            course_id = (
                course["id"]
            )

            course_path = (
                COURSES_ROOT
                / course_id
            )

            if not course_path.exists():
                continue

            pdf_files = sorted(
                course_path.rglob(
                    "*.pdf"
                )
            )

            for file_path in pdf_files:
                document_id = (
                    self._build_document_id(
                        course_id,
                        file_path,
                    )
                )

                rendered_directory = (
                    RENDERED_ROOT
                    / course_id
                    / document_id
                )

                already_indexed = (
                    self.vector_store
                    .document_exists(
                        document_id
                    )
                )

                documents.append(
                    {
                        "course_id": (
                            course_id
                        ),
                        "document_id": (
                            document_id
                        ),
                        "file_path": (
                            file_path
                        ),
                        "document_type": (
                            file_path
                            .parent
                            .name
                        ),
                        "rendered_directory": (
                            rendered_directory
                        ),
                        "already_indexed": (
                            already_indexed
                        ),
                    }
                )

        return documents

    def ingest_document(
        self,
        document,
        force=False,
    ):
        document_id = (
            document[
                "document_id"
            ]
        )

        # -----------------------------
        # Skip documents already indexed
        # -----------------------------

        if (
            not force
            and self.vector_store
            .document_exists(
                document_id
            )
        ):
            existing_chunks = (
                self.vector_store
                .count_chunks_by_document(
                    document_id
                )
            )

            return {
                "success": True,
                "skipped": True,
                "method": None,
                "chunks_created": 0,
                "chunks_embedded": 0,
                "chunks_saved": 0,
                "embedding_failures": 0,
                "existing_chunks": (
                    existing_chunks
                ),
                "error": None,
            }

        # -----------------------------
        # Process new document
        # -----------------------------

        result = (
            self.ingestion_manager
            .ingest_pdf(
                file_path=(
                    document[
                        "file_path"
                    ]
                ),
                document_id=(
                    document_id
                ),
                rendered_output_directory=(
                    document[
                        "rendered_directory"
                    ]
                ),
                course_id=(
                    document[
                        "course_id"
                    ]
                ),
            )
        )

        result["skipped"] = False

        return result

    def ingest_all(
        self,
        dry_run=False,
        force=False,
    ):
        documents = (
            self.discover_documents()
        )

        if dry_run:
            return {
                "success": True,
                "dry_run": True,
                "documents_found": (
                    len(documents)
                ),
                "documents": (
                    documents
                ),
                "documents_ingested": 0,
                "documents_skipped": 0,
                "documents_failed": 0,
                "chunks_saved": 0,
                "errors": [],
            }

        documents_ingested = 0
        documents_skipped = 0
        documents_failed = 0
        total_chunks_saved = 0
        errors = []

        for document in documents:
            result = (
                self.ingest_document(
                    document,
                    force=force,
                )
            )

            if result.get(
                "skipped",
                False,
            ):
                documents_skipped += 1

                continue

            if result["success"]:
                documents_ingested += 1

                total_chunks_saved += (
                    result.get(
                        "chunks_saved",
                        0,
                    )
                )

            else:
                documents_failed += 1

                errors.append(
                    {
                        "document_id": (
                            document[
                                "document_id"
                            ]
                        ),
                        "error": (
                            result[
                                "error"
                            ]
                        ),
                    }
                )

        return {
            "success": (
                documents_failed == 0
            ),
            "dry_run": False,
            "documents_found": (
                len(documents)
            ),
            "documents": documents,
            "documents_ingested": (
                documents_ingested
            ),
            "documents_skipped": (
                documents_skipped
            ),
            "documents_failed": (
                documents_failed
            ),
            "chunks_saved": (
                total_chunks_saved
            ),
            "errors": errors,
        }