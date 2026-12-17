from typing import Protocol, runtime_checkable

from face3d.application.dto.export_dto import (
    ExportResultDto,
)

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
)


@runtime_checkable
class ExportApi(Protocol):
    """Контракт экспорта результатов реконструкции."""

    def export_record(
        self,
        record: HistoryRecordDto,
        target_path: str | None = None,
    ) -> ExportResultDto:
        """Экспортирует результат успешной реконструкции.

        target_path содержит локальный путь назначения.

        Если путь не указан, реализация может
        использовать путь по умолчанию.

        Реальная реализация возвращает успешный статус
        только после фактического сохранения файла.

        Тестовая реализация может имитировать сохранение.
        """
        ...