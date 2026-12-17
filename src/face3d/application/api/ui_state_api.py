from typing import Protocol, runtime_checkable

from face3d.application.dto.ui_state_dto import (
    UiStateDto,
)


@runtime_checkable
class UiStateApi(Protocol):
    """Контракт сохранения состояния интерфейса."""

    def load_state(self) -> UiStateDto:
        """Загружает сохранённое состояние интерфейса.

        Если состояние отсутствует, возвращает
        UiStateDto со значениями по умолчанию.
        """
        ...

    def save_state(
        self,
        state: UiStateDto,
    ) -> None:
        """Сохраняет актуальное состояние интерфейса."""
        ...