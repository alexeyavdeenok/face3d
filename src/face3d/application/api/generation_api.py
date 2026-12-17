from threading import Event
from typing import Protocol, runtime_checkable

from face3d.application.dto.generation_dto import (
    CropRectDto,
    GenerationRequestDto,
    GenerationResultDto,
)


@runtime_checkable
class GenerationApi(Protocol):
    """Контракт подготовки фотографий и реконструкции."""

    def add_photos(
        self,
        current_photos: list[str],
        new_sources: list[str],
    ) -> list[str]:
        """Добавляет фотографии без дублирования."""
        ...

    def remove_photo(
        self,
        current_photos: list[str],
        target: str,
    ) -> list[str]:
        """Удаляет фотографию из текущего набора."""
        ...

    def crop_photo(
        self,
        target: str,
        crop_rect: CropRectDto | None = None,
    ) -> str:
        """Возвращает URI обработанной фотографии.

        Координаты crop_rect нормализованы от 0 до 1.
        При отсутствии crop_rect фотография не изменяется.
        """
        ...

    def start_generation(
        self,
        request: GenerationRequestDto,
        *,
        cancel: Event | None = None,
    ) -> GenerationResultDto:
        """Выполняет реконструкцию.

        Метод блокирующий и вызывается в рабочем потоке.

        Завершённые и неуспешные задания сохраняются
        в общем хранилище истории.

        При отмене возвращается JobStatus.CANCELLED.
        Отменённое задание не добавляется в историю.

        Токен отмены принадлежит конкретному запуску.
        Реализация не должна сбрасывать его состояние.
        """
        ...