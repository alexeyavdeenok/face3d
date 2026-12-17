from __future__ import annotations

from threading import Event, get_native_id

import pytest

from PySide6.QtCore import QCoreApplication, QTimer

from face3d.domain.enums import JobStatus
from face3d.domain.errors import CancelledError

from face3d.application.dto.generation_dto import (
    GenerationRequestDto,
    GenerationResultDto,
)

from face3d.composition.bootstrap import (
    build_mock_container,
)

from face3d.ui.mocks.apis import MockGenerationApi
from face3d.ui.mocks.record_storage import MockRecordStorage

from face3d.ui.workers.qt_generation_executor import (
    QtGenerationExecutor,
)


# ==========================================
# Test API implementations
# ==========================================


class ThreadTrackingGenerationApi(MockGenerationApi):
    """Фиксирует идентификаторы рабочих потоков."""

    def __init__(
        self,
        delay: float = 0.0,
    ) -> None:
        super().__init__(
            storage=MockRecordStorage(),
            delay=delay,
        )

        self.worker_thread_ids: list[int] = []
        self.cancel_events: list[Event | None] = []

    def start_generation(
        self,
        request: GenerationRequestDto,
        *,
        cancel: Event | None = None,
    ) -> GenerationResultDto:

        self.worker_thread_ids.append(
            get_native_id()
        )

        self.cancel_events.append(cancel)

        return super().start_generation(
            request,
            cancel=cancel,
        )


class FailingGenerationApi(MockGenerationApi):
    """Имитирует неожиданное исключение API."""

    def start_generation(
        self,
        request: GenerationRequestDto,
        *,
        cancel: Event | None = None,
    ) -> GenerationResultDto:

        raise RuntimeError(
            "Unexpected generation failure"
        )


class CancelledGenerationApi(MockGenerationApi):
    """Имитирует доменное исключение отмены."""

    def start_generation(
        self,
        request: GenerationRequestDto,
        *,
        cancel: Event | None = None,
    ) -> GenerationResultDto:

        raise CancelledError(
            "Generation cancelled"
        )


# ==========================================
# Fixtures
# ==========================================


@pytest.fixture
def request_dto():
    return GenerationRequestDto(
        photo_urls=(
            "file:///photo.jpg",
        ),
        parameters=(),
    )


@pytest.fixture
def executor_factory(qtbot):
    executors: list[QtGenerationExecutor] = []

    def create(api):
        executor = QtGenerationExecutor(api)

        executors.append(executor)

        return executor

    yield create

    # Не оставляем работающие QThread
    # даже при падении теста.
    for executor in executors:
        if executor.is_running:
            executor.cancel()

            if not executor.shutdown(
                timeout_ms=5000
            ):
                pytest.fail(
                    "Generation thread did not stop"
                )

            qtbot.waitUntil(
                lambda: not executor.is_running,
                timeout=5000,
            )


# ==========================================
# Thread isolation
# ==========================================


def test_generation_runs_in_separate_thread(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi()

    executor = executor_factory(api)

    gui_thread_id = get_native_id()

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    qtbot.waitUntil(
        lambda: bool(results or errors),
        timeout=5000,
    )

    assert not errors
    assert len(results) == 1

    assert len(api.worker_thread_ids) == 1

    worker_thread_id = (
        api.worker_thread_ids[0]
    )

    assert worker_thread_id != gui_thread_id

    assert results[0].status == JobStatus.DONE


def test_finished_callback_runs_in_gui_thread(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi()

    executor = executor_factory(api)

    gui_thread_id = get_native_id()

    callback_thread_ids = []
    results = []
    errors = []

    def on_finished(result):
        callback_thread_ids.append(
            get_native_id()
        )

        results.append(result)

    executor.start(
        request=request_dto,
        on_finished=on_finished,
        on_error=errors.append,
    )

    qtbot.waitUntil(
        lambda: bool(results or errors),
        timeout=5000,
    )

    assert not errors

    assert callback_thread_ids == [
        gui_thread_id,
    ]

    assert api.worker_thread_ids[0] != (
        gui_thread_id
    )


# ==========================================
# GUI responsiveness
# ==========================================


def test_gui_event_loop_remains_responsive(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi(
        delay=10.0,
    )

    executor = executor_factory(api)

    results = []
    errors = []
    timer_events = []

    timer = QTimer()
    timer.setInterval(20)

    timer.timeout.connect(
        lambda: timer_events.append(
            get_native_id()
        )
    )

    timer.start()

    try:
        executor.start(
            request=request_dto,
            on_finished=results.append,
            on_error=errors.append,
        )

        qtbot.waitUntil(
            lambda: len(timer_events) >= 3,
            timeout=3000,
        )

        # Таймер продолжает работать,
        # пока выполняется генерация.
        assert executor.is_running

        assert not results
        assert not errors

        assert all(
            thread_id == get_native_id()
            for thread_id in timer_events
        )

        executor.cancel()

        qtbot.waitUntil(
            lambda: not executor.is_running,
            timeout=5000,
        )

        assert not errors
        assert len(results) == 1

        assert results[0].status == (
            JobStatus.CANCELLED
        )

    finally:
        timer.stop()


# ==========================================
# Executor lifecycle
# ==========================================


def test_executor_is_idle_initially(
    executor_factory,
):
    api = ThreadTrackingGenerationApi()

    executor = executor_factory(api)

    assert not executor.is_running
    assert not executor.is_cancel_requested


def test_executor_returns_to_idle_after_generation(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi()

    executor = executor_factory(api)

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    assert executor.is_running

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors
    assert len(results) == 1

    assert not executor.is_cancel_requested


def test_duplicate_generation_is_rejected(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi(
        delay=10.0,
    )

    executor = executor_factory(api)

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    with pytest.raises(RuntimeError):
        executor.start(
            request=request_dto,
            on_finished=results.append,
            on_error=errors.append,
        )

    executor.cancel()

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors
    assert len(results) == 1

    assert results[0].status == (
        JobStatus.CANCELLED
    )


def test_cancel_when_idle_is_safe(
    executor_factory,
):
    api = ThreadTrackingGenerationApi()

    executor = executor_factory(api)

    executor.cancel()
    executor.cancel()

    assert not executor.is_running
    assert not executor.is_cancel_requested


# ==========================================
# Cancellation
# ==========================================


def test_cancel_generation(
    qtbot,
    executor_factory,
    request_dto,
):
    container = build_mock_container(
        generation_delay=10.0,
    )

    executor = executor_factory(
        container.generation_api
    )

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    executor.cancel()

    assert executor.is_cancel_requested

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors
    assert len(results) == 1

    assert results[0].status == (
        JobStatus.CANCELLED
    )

    assert not executor.is_cancel_requested

    assert not container.history_api.list_records()


def test_repeated_cancel_is_safe(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi(
        delay=10.0,
    )

    executor = executor_factory(api)

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    executor.cancel()
    executor.cancel()
    executor.cancel()

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors
    assert len(results) == 1

    assert results[0].status == (
        JobStatus.CANCELLED
    )


def test_next_generation_after_cancellation(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi(
        delay=10.0,
    )

    executor = executor_factory(api)

    results = []
    errors = []

    # Первая генерация.
    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    # Дожидаемся входа в Application API.
    qtbot.waitUntil(
        lambda: len(api.cancel_events) == 1,
        timeout=5000,
    )

    executor.cancel()

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors

    assert results[0].status == (
        JobStatus.CANCELLED
    )

    # Вторая генерация.
    api.delay = 0.0

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors
    assert len(results) == 2

    assert results[1].status == JobStatus.DONE

    # Проверяем изоляцию токенов отмены.
    assert len(api.cancel_events) == 2

    first_event = api.cancel_events[0]
    second_event = api.cancel_events[1]

    assert first_event is not None
    assert second_event is not None

    assert first_event is not second_event

    assert first_event.is_set()
    assert not second_event.is_set()


# ==========================================
# Error handling
# ==========================================


def test_api_exception_calls_error_callback(
    qtbot,
    executor_factory,
    request_dto,
):
    api = FailingGenerationApi(
        storage=MockRecordStorage(),
    )

    executor = executor_factory(api)

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not results

    assert errors == [
        "Unexpected generation failure",
    ]


def test_error_callback_runs_in_gui_thread(
    qtbot,
    executor_factory,
    request_dto,
):
    api = FailingGenerationApi(
        storage=MockRecordStorage(),
    )

    executor = executor_factory(api)

    gui_thread_id = get_native_id()

    callback_thread_ids = []
    results = []
    errors = []

    def on_error(message):
        callback_thread_ids.append(
            get_native_id()
        )

        errors.append(message)

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=on_error,
    )

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not results
    assert len(errors) == 1

    assert callback_thread_ids == [
        gui_thread_id,
    ]


def test_domain_cancelled_error_returns_cancelled_result(
    qtbot,
    executor_factory,
    request_dto,
):
    api = CancelledGenerationApi(
        storage=MockRecordStorage(),
    )

    executor = executor_factory(api)

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors
    assert len(results) == 1

    assert results[0].status == (
        JobStatus.CANCELLED
    )


# ==========================================
# Shutdown
# ==========================================


def test_shutdown_when_idle(
    executor_factory,
):
    api = ThreadTrackingGenerationApi()

    executor = executor_factory(api)

    assert executor.shutdown()


def test_shutdown_during_generation(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi(
        delay=10.0,
    )

    executor = executor_factory(api)

    results = []
    errors = []

    executor.start(
        request=request_dto,
        on_finished=results.append,
        on_error=errors.append,
    )

    assert executor.shutdown(
        timeout_ms=5000
    )

    # Обрабатываем отложенные сигналы Qt.
    qtbot.waitUntil(
        lambda: not executor.is_running,
        timeout=5000,
    )

    assert not errors
    assert len(results) == 1

    assert results[0].status == (
        JobStatus.CANCELLED
    )


# ==========================================
# Callback lifecycle
# ==========================================


def test_next_generation_can_start_from_callback(
    qtbot,
    executor_factory,
    request_dto,
):
    api = ThreadTrackingGenerationApi()

    executor = executor_factory(api)

    results = []
    errors = []

    def on_finished(result):
        results.append(result)

        if len(results) == 1:
            executor.start(
                request=request_dto,
                on_finished=on_finished,
                on_error=errors.append,
            )

    executor.start(
        request=request_dto,
        on_finished=on_finished,
        on_error=errors.append,
    )

    qtbot.waitUntil(
        lambda: len(results) == 2 or bool(errors),
        timeout=5000,
    )

    assert not errors
    assert len(results) == 2
    assert not executor.is_running

    assert all(
        result.status == JobStatus.DONE
        for result in results
    )