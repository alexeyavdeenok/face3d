from typing import Protocol, runtime_checkable

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
)


@runtime_checkable
class PreviewApi(Protocol):
    """Контракт просмотра фотографий и результатов."""

    def open_photo_preview(
        self,
        photo_url: str,
    ) -> None:
        """Открывает фотографию для просмотра."""
        ...

    def open_record_preview(
        self,
        record: HistoryRecordDto,
    ) -> None:
        """Открывает результат успешной реконструкции.

        Конкретный способ просмотра определяется
        реализацией: браузер или встроенный viewer.

        Raises:
            ValueError: результат недоступен.
        """
        ...