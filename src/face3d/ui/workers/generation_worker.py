from __future__ import annotations

from typing import Any

from PySide6.QtCore import QObject, Signal, Slot

from face3d.application.api.generation_api import GenerationApi


class GenerationWorker(QObject):

    succeeded = Signal(object)
    failed = Signal(str)
    finished = Signal()

    def __init__(
        self,
        api: GenerationApi,
        photos: list[str],
        settings: list[dict[str, Any]],
    ) -> None:

        super().__init__()

        self._api = api
        self._photos = photos
        self._settings = settings

    @Slot()
    def run(self) -> None:
        try:
            result = self._api.start_generation(
                self._photos,
                self._settings,
            )

            self.succeeded.emit(result)

        except Exception as exc:
            self.failed.emit(str(exc))

        finally:
            self.finished.emit()