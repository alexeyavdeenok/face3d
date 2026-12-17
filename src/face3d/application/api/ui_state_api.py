from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class UiStateApi(Protocol):
    """Контракт сохранения и восстановления состояния UI."""

    def load_state(self) -> dict[str, Any]:
        """Загружает сохранённое состояние интерфейса."""
        ...

    def save_state(self, state: dict[str, Any]) -> None:
        """Сохраняет актуальное состояние интерфейса."""
        ...
