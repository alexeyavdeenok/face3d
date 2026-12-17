from typing import Protocol, runtime_checkable

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
    HistoryFiltersDto,
    HistoryFilterOptionsDto,
)


@runtime_checkable
class HistoryApi(Protocol):
    """Контракт доступа к истории реконструкций."""

    def list_records(
        self,
        filters: HistoryFiltersDto | None = None,
    ) -> list[HistoryRecordDto]:
        """Возвращает отфильтрованные записи истории.

        При отсутствии фильтров возвращает все записи,
        отсортированные от новых к старым.
        """
        ...

    def get_filter_options(
        self,
    ) -> HistoryFilterOptionsDto:
        """Возвращает доступные статусы, даты и сортировки."""
        ...

    def get_record(
        self,
        record_id: str,
    ) -> HistoryRecordDto | None:
        """Возвращает запись по ID или None."""
        ...

    def delete_record(
        self,
        record_id: str,
    ) -> bool:
        """Удаляет запись и связанные с ней результаты.

        Возвращает True при успешном удалении.
        Возвращает False, если запись не существует.
        """
        ...