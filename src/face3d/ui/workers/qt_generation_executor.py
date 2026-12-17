from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from typing import Any

from PySide6.QtCore import (
    QObject,
    QThread,
    Qt,
    Slot,
)

from face3d.application.api.generation_api import (
    GenerationApi,
    GenerationResult,
)

from face3d.ui.workers.generation_worker import (
    GenerationWorker,
)


class QtGenerationExecutor(QObject):

    def __init__(
        self,
        api: GenerationApi,
        parent: QObject | None = None,
    ) -> None:

        super().__init__(parent)

        self._api = api

        self._thread: QThread | None = None
        self._worker: GenerationWorker | None = None

        self._on_finished = None
        self._on_error = None

        self._result: GenerationResult | None = None
        self._error: str | None = None

        self._cancel_requested = False

    @property
    def is_running(self) -> bool:
        return self._thread is not None

    def start(
        self,
        photos: list[str],
        settings: list[dict[str, Any]],
        on_finished: Callable[[GenerationResult], None],
        on_error: Callable[[str], None],
    ) -> None:

        if self.is_running:
            raise RuntimeError("Generation is already running")

        self._on_finished = on_finished
        self._on_error = on_error

        self._result = None
        self._error = None
        self._cancel_requested = False

        thread = QThread(self)

        worker = GenerationWorker(
            api=self._api,
            photos=list(photos),
            settings=deepcopy(settings),
        )

        worker.moveToThread(thread)

        self._thread = thread
        self._worker = worker

        thread.started.connect(worker.run)

        worker.succeeded.connect(
            self._receive_result,
            Qt.ConnectionType.QueuedConnection,
        )

        worker.failed.connect(
            self._receive_error,
            Qt.ConnectionType.QueuedConnection,
        )

        worker.finished.connect(thread.quit)

        thread.finished.connect(worker.deleteLater)
        thread.finished.connect(self._on_thread_finished)
        thread.finished.connect(thread.deleteLater)

        thread.start()

    @Slot(object)
    def _receive_result(self, result: GenerationResult) -> None:
        self._result = result

    @Slot(str)
    def _receive_error(self, message: str) -> None:
        self._error = message

    @Slot()
    def _on_thread_finished(self) -> None:
        result = self._result
        error = self._error

        on_finished = self._on_finished
        on_error = self._on_error

        self._thread = None
        self._worker = None

        self._on_finished = None
        self._on_error = None

        self._result = None
        self._error = None
        self._cancel_requested = False

        if error is not None:
            if on_error is not None:
                on_error(error)

        elif result is not None:
            if on_finished is not None:
                on_finished(result)

        elif on_error is not None:
            on_error("Генерация завершилась без результата.")

    def cancel(self) -> None:
        if not self.is_running:
            return

        if self._cancel_requested:
            return

        self._cancel_requested = True

        try:
            self._api.cancel_generation()
        except Exception:
            self._cancel_requested = False
            raise