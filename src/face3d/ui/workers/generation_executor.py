from collections.abc import Callable
from typing import Any, Protocol

from face3d.application.api.generation_api import GenerationResult


class GenerationExecutor(Protocol):

    def start(
        self,
        photos: list[str],
        settings: list[dict[str, Any]],
        on_finished: Callable[[GenerationResult], None],
        on_error: Callable[[str], None],
    ) -> None:
        ...

    def cancel(self) -> None:
        ...

    @property
    def is_running(self) -> bool:
        ...