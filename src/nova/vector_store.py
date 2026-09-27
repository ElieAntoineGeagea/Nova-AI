import json
import sqlite3
from pathlib import Path


class VectorStore:
    def __init__(
        self,
        database_path,
    ):
        self.database_path = Path(
            database_path
        )

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self._create_table()
        self._upgrade_table()

    def _connect(self):
        return sqlite3.connect(
            self.database_path
        )

    def _create_table(self):
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    course_id TEXT,
                    document_id TEXT NOT NULL,
                    page_number INTEGER,
                    chunk_index INTEGER,
                    text TEXT NOT NULL,
                    embedding TEXT NOT NULL
                )
                """
            )

    def _upgrade_table(self):
        with self._connect() as connection:
            columns = connection.execute(
                """
                PRAGMA table_info(chunks)
                """
            ).fetchall()

            column_names = [
                column[1]
                for column in columns
            ]

            if (
                "course_id"
                not in column_names
            ):
                connection.execute(
                    """
                    ALTER TABLE chunks
                    ADD COLUMN course_id TEXT
                    """
                )

    def save_chunk(
        self,
        chunk,
    ):
        embedding = chunk.get(
            "embedding"
        )

        if not embedding:
            return {
                "success": False,
                "error": (
                    "Chunk has no embedding"
                ),
            }

        try:
            embedding_json = (
                json.dumps(
                    embedding
                )
            )

            with self._connect() as connection:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO chunks (
                        chunk_id,
                        course_id,
                        document_id,
                        page_number,
                        chunk_index,
                        text,
                        embedding
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        chunk[
                            "chunk_id"
                        ],
                        chunk.get(
                            "course_id"
                        ),
                        chunk[
                            "document_id"
                        ],
                        chunk.get(
                            "page_number"
                        ),
                        chunk.get(
                            "chunk_index"
                        ),
                        chunk[
                            "text"
                        ],
                        embedding_json,
                    ),
                )

            return {
                "success": True,
                "error": None,
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(
                    error
                ),
            }

    def save_chunks(
        self,
        chunks,
    ):
        saved = 0
        failed = 0

        for chunk in chunks:
            result = (
                self.save_chunk(
                    chunk
                )
            )

            if result[
                "success"
            ]:
                saved += 1

            else:
                failed += 1

        return {
            "saved": saved,
            "failed": failed,
        }

    def get_all_chunks(
        self,
    ):
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    chunk_id,
                    course_id,
                    document_id,
                    page_number,
                    chunk_index,
                    text,
                    embedding
                FROM chunks
                """
            ).fetchall()

        chunks = []

        for row in rows:
            chunks.append(
                {
                    "chunk_id": row[0],
                    "course_id": row[1],
                    "document_id": row[2],
                    "page_number": row[3],
                    "chunk_index": row[4],
                    "text": row[5],
                    "embedding": (
                        json.loads(
                            row[6]
                        )
                    ),
                }
            )

        return chunks

    def get_chunks_by_course(
        self,
        course_id,
    ):
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    chunk_id,
                    course_id,
                    document_id,
                    page_number,
                    chunk_index,
                    text,
                    embedding
                FROM chunks
                WHERE course_id = ?
                """,
                (
                    course_id,
                ),
            ).fetchall()

        chunks = []

        for row in rows:
            chunks.append(
                {
                    "chunk_id": row[0],
                    "course_id": row[1],
                    "document_id": row[2],
                    "page_number": row[3],
                    "chunk_index": row[4],
                    "text": row[5],
                    "embedding": (
                        json.loads(
                            row[6]
                        )
                    ),
                }
            )

        return chunks

    def get_chunks_by_document(
        self,
        document_id,
    ):
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    chunk_id,
                    course_id,
                    document_id,
                    page_number,
                    chunk_index,
                    text,
                    embedding
                FROM chunks
                WHERE document_id = ?
                ORDER BY
                    page_number,
                    chunk_index
                """,
                (
                    document_id,
                ),
            ).fetchall()

        chunks = []

        for row in rows:
            chunks.append(
                {
                    "chunk_id": row[0],
                    "course_id": row[1],
                    "document_id": row[2],
                    "page_number": row[3],
                    "chunk_index": row[4],
                    "text": row[5],
                    "embedding": (
                        json.loads(
                            row[6]
                        )
                    ),
                }
            )

        return chunks

    def count_chunks_by_document(
        self,
        document_id,
    ):
        with self._connect() as connection:
            result = connection.execute(
                """
                SELECT COUNT(*)
                FROM chunks
                WHERE document_id = ?
                """,
                (
                    document_id,
                ),
            ).fetchone()

        return result[0]

    def document_exists(
        self,
        document_id,
    ):
        return (
            self.count_chunks_by_document(
                document_id
            )
            > 0
        )

    def count_chunks(
        self,
    ):
        with self._connect() as connection:
            result = connection.execute(
                """
                SELECT COUNT(*)
                FROM chunks
                """
            ).fetchone()

        return result[0]