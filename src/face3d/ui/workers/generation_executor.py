from collections.abc import Callable
from typing import Protocol, runtime_checkable

from face3d.application.dto.generation_dto import (
    GenerationRequestDto,
    GenerationResultDto,
)


GenerationFinishedCallback = Callable[
    [GenerationResultDto],
    None,
]

GenerationErrorCallback = Callable[
    [str],
    None,
]


@runtime_checkable
class GenerationExecutor(Protocol):
    """Контракт исполнителя реконструкции."""

    @property
    def is_running(self) -> bool:
        """Выполняется ли операция."""
        ...

    def start(
        self,
        request: GenerationRequestDto,
        on_finished: GenerationFinishedCallback,
        on_error: GenerationErrorCallback,
    ) -> None:
        """Запускает реконструкцию.

        После завершения вызывает один из callbacks:
        on_finished или on_error.

        Повторный запуск во время выполнения запрещён.
        """
        ...

    def cancel(self) -> None:
        """Запрашивает отмену текущей операции.

        Метод не должен блокировать вызывающий поток.
        """
        ...