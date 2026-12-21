from __future__ import annotations

import logging
import re
import shutil
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from uuid import uuid4

from face3d.application.dto.history_dto import HistoryRecordDto
from face3d.domain.enums import JobStatus
from face3d.domain.errors import PersistenceError


_logger = logging.getLogger(__name__)


class SQLiteHistoryRepository:
    """Хранит метаданные в SQLite, а превью и модели в каталоге Face3D."""

    def __init__(self, data_dir: Path) -> None:
        root = Path(data_dir).resolve()
        self._database = root / "history.sqlite3"
        self._files = root / "output" / "history"
        self._ready = False
        self._lock = Lock()
        try:
            self._ensure_ready()
        except PersistenceError:
            # Не закрываем приложение при недоступности БД. Следующее обращение
            # повторит попытку и передаст ошибку существующему обработчику UI.
            _logger.exception("Не удалось открыть историю при запуске Face3D.")

    def _ensure_ready(self) -> None:
        with self._lock:
            if not self._ready:
                self._initialize()
                self._ready = True

    def _initialize(self) -> None:
        try:
            self._files.mkdir(mode=0o700, parents=True, exist_ok=True)
        except OSError as exc:
            raise PersistenceError("Не удалось создать каталог истории Face3D.") from exc

        with self._connection() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('done', 'failed')),
                    duration_seconds REAL NOT NULL CHECK (duration_seconds >= 0),
                    info_text TEXT NOT NULL,
                    file_key TEXT NOT NULL UNIQUE,
                    has_preview INTEGER NOT NULL CHECK (has_preview IN (0, 1))
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS pending_cleanup (
                    file_key TEXT PRIMARY KEY NOT NULL
                )
            """)
            pending = db.execute("SELECT file_key FROM pending_cleanup").fetchall()

        for row in pending:
            self._finish_cleanup(row["file_key"])

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        # Генерация работает в QThread, просмотр истории — в потоке интерфейса.
        # Соединение создаёт и закрывает тот поток, который выполняет операцию.
        try:
            with closing(sqlite3.connect(self._database, timeout=5)) as db:
                db.row_factory = sqlite3.Row
                with db:
                    yield db
        except sqlite3.Error as exc:
            raise PersistenceError(
                "Не удалось прочитать или сохранить историю Face3D."
            ) from exc

    def _file_base(self, key: str) -> Path:
        # Из БД принимается только имя, созданное приложением, без путей.
        if not re.fullmatch(r"[0-9a-f]{32}", key):
            raise PersistenceError("Повреждён идентификатор файлов истории.")
        return self._files / key

    def _record(self, row: sqlite3.Row) -> HistoryRecordDto:
        base = self._file_base(row["file_key"])
        status = JobStatus(row["status"])
        return HistoryRecordDto(
            id=str(row["id"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            status=status,
            duration_seconds=row["duration_seconds"],
            info_text=row["info_text"],
            preview_url=base.with_suffix(".jpg").as_uri() if row["has_preview"] else None,
            model_path=str(base.with_suffix(".obj")) if status == JobStatus.DONE else None,
        )

    def add(
        self,
        *,
        created_at: datetime,
        status: JobStatus,
        duration_seconds: float,
        info_text: str,
        preview_jpeg: bytes | None = None,
        model_path: Path | None = None,
    ) -> HistoryRecordDto:
        self._ensure_ready()
        if status not in (JobStatus.DONE, JobStatus.FAILED):
            raise ValueError("В историю попадают только успехи и ошибки.")
        if (status == JobStatus.DONE) != (model_path is not None):
            raise ValueError("Успешная запись должна содержать модели OBJ и PLY.")

        # Имена не зависят от счётчика, имени фото и старых файлов в output.
        key = uuid4().hex
        base = self._file_base(key)
        created: list[Path] = []
        try:
            if model_path is not None:
                for suffix in (".obj", ".ply"):
                    path = base.with_suffix(suffix)
                    with (
                        model_path.with_suffix(suffix).open("rb") as src,
                        path.open("xb") as dst,
                    ):
                        created.append(path)
                        shutil.copyfileobj(src, dst)
            if preview_jpeg is not None:
                path = base.with_suffix(".jpg")
                with path.open("xb") as dst:
                    created.append(path)
                    dst.write(preview_jpeg)

            # Не удерживаем блокировку SQLite во время инференса и копирования.
            with self._connection() as db:
                cursor = db.execute(
                    """
                    INSERT INTO history
                        (created_at, status, duration_seconds, info_text, file_key, has_preview)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        created_at.astimezone(timezone.utc).isoformat(),
                        status.value,
                        duration_seconds,
                        info_text,
                        key,
                        int(preview_jpeg is not None),
                    ),
                )
                row = db.execute(
                    "SELECT * FROM history WHERE id = ?", (cursor.lastrowid,)
                ).fetchone()
                record = self._record(row)
            return record
        except Exception as exc:
            # При откате БД убираем только файлы, созданные этой операцией.
            for path in created:
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    _logger.warning("Не удалось удалить неполный файл %s", path)
            if isinstance(exc, OSError):
                raise PersistenceError("Не удалось сохранить файлы реконструкции.") from exc
            raise

    def list_all(self) -> list[HistoryRecordDto]:
        self._ensure_ready()
        with self._connection() as db:
            rows = db.execute("SELECT * FROM history ORDER BY id DESC").fetchall()
        return [self._record(row) for row in rows]

    def get(self, record_id: str) -> HistoryRecordDto | None:
        self._ensure_ready()
        with self._connection() as db:
            row = db.execute(
                "SELECT * FROM history WHERE id = ?", (record_id,)
            ).fetchone()
        return self._record(row) if row is not None else None

    def delete(self, record_id: str) -> bool:
        self._ensure_ready()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT file_key FROM history WHERE id = ?", (record_id,)
            ).fetchone()
            if row is None:
                return False
            key = row["file_key"]
            self._file_base(key)
            db.execute("INSERT INTO pending_cleanup VALUES (?)", (key,))
            db.execute("DELETE FROM history WHERE id = ?", (record_id,))

        # Сначала фиксируем удаление записи. Если файл занят или приложение
        # закроется, следующая инициализация повторит очистку.
        self._finish_cleanup(key)
        return True

    def _finish_cleanup(self, key: str) -> None:
        try:
            base = self._file_base(key)
            for suffix in (".jpg", ".obj", ".ply"):
                base.with_suffix(suffix).unlink(missing_ok=True)
            with self._connection() as db:
                db.execute("DELETE FROM pending_cleanup WHERE file_key = ?", (key,))
        except (OSError, PersistenceError):
            _logger.warning("Очистка файлов истории отложена.", exc_info=True)