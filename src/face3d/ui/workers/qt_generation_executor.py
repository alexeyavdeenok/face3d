from __future__ import annotations

from threading import Event

from PySide6.QtCore import (
    QObject,
    QThread,
    Qt,
    Slot,
)

from face3d.application.api.generation_api import GenerationApi

from face3d.application.dto.generation_dto import (
    GenerationRequestDto,
    GenerationResultDto,
)

from face3d.ui.workers.generation_executor import (
    GenerationFinishedCallback,
    GenerationErrorCallback,
)

from face3d.ui.workers.generation_worker import (
    GenerationWorker,
)


class QtGenerationExecutor(QObject):
    """Асинхронный исполнитель реконструкции на базе QThread."""

    def __init__(
        self,
        api: GenerationApi,
        parent: QObject | None = None,
    ) -> None:

        super().__init__(parent)

        self._api = api

        self._thread: QThread | None = None
        self._worker: GenerationWorker | None = None

        self._cancel_event: Event | None = None

        self._on_finished: (
            GenerationFinishedCallback | None
        ) = None

        self._on_error: (
            GenerationErrorCallback | None
        ) = None

        self._result: GenerationResultDto | None = None
        self._error: str | None = None

    # ==========================================
    # Состояние исполнителя
    # ==========================================

    @property
    def is_running(self) -> bool:
        return self._thread is not None

    @property
    def is_cancel_requested(self) -> bool:
        event = self._cancel_event

        return (
            event is not None
            and event.is_set()
        )

    # ==========================================
    # Запуск генерации
    # ==========================================

    def start(
        self,
        request: GenerationRequestDto,
        on_finished: GenerationFinishedCallback,
        on_error: GenerationErrorCallback,
    ) -> None:

        if self.is_running:
            raise RuntimeError(
                "Generation is already running"
            )

        cancel_event = Event()

        thread = QThread(self)

        worker = GenerationWorker(
            api=self._api,
            request=request,
            cancel_event=cancel_event,
        )

        worker.moveToThread(thread)

        self._thread = thread
        self._worker = worker

        self._cancel_event = cancel_event

        self._on_finished = on_finished
        self._on_error = on_error

        self._result = None
        self._error = None

        # ----------------------------------------
        # Запуск Worker
        # ----------------------------------------

        thread.started.connect(
            worker.run
        )

        # ----------------------------------------
        # Передача результата в GUI-поток
        # ----------------------------------------

        worker.succeeded.connect(
            self._receive_result,
            Qt.ConnectionType.QueuedConnection,
        )

        worker.failed.connect(
            self._receive_error,
            Qt.ConnectionType.QueuedConnection,
        )

        # ----------------------------------------
        # Остановка рабочего потока
        # ----------------------------------------

        worker.finished.connect(
            thread.quit,
            Qt.ConnectionType.DirectConnection,
        )

        # Worker удаляется в своём потоке.
        thread.finished.connect(
            worker.deleteLater
        )

        # Финализация выполняется в GUI-потоке.
        thread.finished.connect(
            self._on_thread_finished,
            Qt.ConnectionType.QueuedConnection,
        )

        # QThread будет удалён только после wait()
        # внутри _on_thread_finished.

        thread.start()

    # ==========================================
    # Получение результата
    # ==========================================

    @Slot(object)
    def _receive_result(
        self,
        result: GenerationResultDto,
    ) -> None:

        self._result = result

    @Slot(str)
    def _receive_error(
        self,
        message: str,
    ) -> None:

        self._error = message

    # ==========================================
    # Завершение операции
    # ==========================================

    @Slot()
    def _on_thread_finished(self) -> None:

        thread = self._thread
        worker = self._worker

        if thread is None:
            return

        # Сигнал finished уже получен.
        # Дожидаемся полного завершения потока,
        # включая освобождение его ресурсов.
        thread.wait()

        result = self._result
        error = self._error

        on_finished = self._on_finished
        on_error = self._on_error

        # Теперь можно безопасно сбросить
        # состояние текущей операции.
        self._reset_state()

        # QThread принадлежит GUI-потоку.
        # Удаляем его через очередь событий Qt.
        thread.deleteLater()

        # Освобождаем локальную Python-ссылку
        # только после завершения потока.
        del worker

        # Executor уже готов к следующему запуску.

        if error is not None:
            if on_error is not None:
                on_error(error)

            return

        if result is not None:
            if on_finished is not None:
                on_finished(result)

            return

        if on_error is not None:
            on_error(
                "Генерация завершилась без результата."
            )

    def _reset_state(self) -> None:

        self._worker = None
        self._thread = None

        self._cancel_event = None

        self._on_finished = None
        self._on_error = None

        self._result = None
        self._error = None

    # ==========================================
    # Отмена генерации
    # ==========================================

    def cancel(self) -> None:
        """Неблокирующий запрос отмены."""

        event = self._cancel_event

        if event is None:
            return

        event.set()

    # ==========================================
    # Завершение работы приложения
    # ==========================================

    def shutdown(
        self,
        timeout_ms: int = 5000,
    ) -> bool:
        """Запрашивает отмену и ожидает завершения потока.

        Вызывается только из главного потока.
        """

        thread = self._thread

        if thread is None:
            return True

        self.cancel()

        return thread.wait(timeout_ms)