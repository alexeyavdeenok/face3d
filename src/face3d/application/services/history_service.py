from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Protocol

from face3d.application.dto.history_dto import (
    HistoryFilterOptionsDto,
    HistoryFiltersDto,
    HistoryRecordDto,
    HistorySort,
)
from face3d.domain.enums import JobStatus


class HistoryRepository(Protocol):
    """Порт хранения завершённых реконструкций и их файлов."""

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
        """Сохраняет запись, превью и пару OBJ/PLY, присваивает постоянный ID."""
        ...

    def get(self, record_id: str) -> HistoryRecordDto | None: ...

    def list_all(self) -> list[HistoryRecordDto]:
        """Читает только метаданные, без содержимого моделей и фотографий."""
        ...

    def delete(self, record_id: str) -> bool: ...


class HistoryService:
    """Реализация HistoryApi. Фильтры дат используют местное время, как и UI."""

    def __init__(self, repository: HistoryRepository) -> None:
        self._repository = repository

    def list_records(
        self, filters: HistoryFiltersDto | None = None
    ) -> list[HistoryRecordDto]:
        filters = filters or HistoryFiltersDto()
        records = [
            record
            for record in self._repository.list_all()
            if (filters.status is None or record.status == filters.status)
            and (
                filters.date is None
                or record.created_at.astimezone().date() == filters.date
            )
        ]
        if filters.sort == HistorySort.DURATION:
            records.sort(key=lambda r: (r.duration_seconds, r.created_at))
        else:
            records.sort(
                key=lambda r: r.created_at,
                reverse=filters.sort == HistorySort.NEWEST,
            )
        return records

    def get_filter_options(self) -> HistoryFilterOptionsDto:
        records = self._repository.list_all()
        statuses = {record.status for record in records}
        dates = {record.created_at.astimezone().date() for record in records}
        return HistoryFilterOptionsDto(
            statuses=tuple(status for status in JobStatus if status in statuses),
            dates=tuple(sorted(dates, reverse=True)),
        )

    def get_record(self, record_id: str) -> HistoryRecordDto | None:
        return self._repository.get(record_id)

    def delete_record(self, record_id: str) -> bool:
        return self._repository.delete(record_id)