from __future__ import annotations

import logging
import os
import shutil
from pathlib import Path
from tempfile import gettempdir
from urllib.parse import unquote, urlsplit

from face3d.application.dto.export_dto import (
    ExportResultDto,
    ExportStatus,
)
from face3d.application.dto.history_dto import HistoryRecordDto
from face3d.domain.enums import JobStatus


_logger = logging.getLogger(__name__)


class LocalExportApi:
    """Copies the selected OBJ or PLY reconstruction to its destination."""

    def export_record(
        self,
        record: HistoryRecordDto,
        target_path: str | None = None,
    ) -> ExportResultDto:
        if record.status != JobStatus.DONE or not record.model_path:
            return ExportResultDto(
                record_id=record.id,
                path=None,
                status=ExportStatus.ERROR,
                error_code="RESULT_NOT_AVAILABLE",
                info_text="Результат реконструкции недоступен.",
            )

        source = Path(record.model_path)
        destination = _local_path(
            target_path
            if target_path
            else str(Path(gettempdir()) / f"face3d_{record.id}.obj")
        )
        if not destination.suffix:
            destination = destination.with_suffix(".obj")
        suffix = destination.suffix.lower()
        if suffix not in {".obj", ".ply"}:
            return ExportResultDto(
                record_id=record.id,
                path=None,
                status=ExportStatus.ERROR,
                error_code="UNSUPPORTED_FORMAT",
                info_text="Поддерживаются только форматы OBJ и PLY.",
            )

        model_source = source.with_suffix(suffix)
        if not model_source.is_file():
            return ExportResultDto(
                record_id=record.id,
                path=None,
                status=ExportStatus.ERROR,
                error_code="MODEL_FILE_NOT_FOUND",
                info_text=f"Файл модели не найден: {model_source}",
            )

        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(model_source, destination)
        except OSError as exc:
            _logger.exception("Could not export generated model.")
            return ExportResultDto(
                record_id=record.id,
                path=None,
                status=ExportStatus.ERROR,
                error_code="EXPORT_FAILED",
                info_text=str(exc) or "Не удалось сохранить модель.",
            )

        return ExportResultDto(
            record_id=record.id,
            path=str(destination),
            status=ExportStatus.SUCCESS,
            info_text="Экспорт модели завершён.",
        )


def _local_path(value: str) -> Path:
    parsed = urlsplit(value)
    if parsed.scheme.lower() == "file":
        decoded_path = unquote(parsed.path)
        if os.name == "nt" and len(decoded_path) > 2:
            if decoded_path[0] == "/" and decoded_path[2] == ":":
                decoded_path = decoded_path[1:]
        if parsed.netloc:
            decoded_path = f"//{parsed.netloc}{decoded_path}"
        return Path(decoded_path)
    if parsed.scheme and not (
        len(parsed.scheme) == 1 and len(value) > 2 and value[1] == ":"
    ):
        raise ValueError("Export destination must be a local file.")
    return Path(value)
