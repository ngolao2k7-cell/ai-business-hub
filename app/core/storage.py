import sqlite3
from pathlib import Path

from app.core.config import settings
from app.models.schemas import Project


class ProjectStore:
    """Small SQLite repository; project records survive application restarts."""

    def __init__(self, database_path: str | None = None) -> None:
        self.database_path = Path(database_path or settings.database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS projects (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL
                )"""
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def save(self, project: Project) -> Project:
        with self._connect() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO projects (id, payload) VALUES (?, ?)",
                (str(project.id), project.model_dump_json()),
            )
        return project

    def list(self) -> list[Project]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT payload FROM projects ORDER BY rowid DESC"
            ).fetchall()
        return [Project.model_validate_json(row["payload"]) for row in rows]
