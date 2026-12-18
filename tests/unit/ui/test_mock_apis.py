from threading import Event, Thread

import pytest

from face3d.domain.enums import JobStatus

from face3d.application.dto.generation_dto import (
    GenerationRequestDto,
)

from face3d.application.dto.history_dto import (
    HistoryFiltersDto,
    HistorySort,
)

from face3d.application.dto.export_dto import (
    ExportStatus,
)

from face3d.application.dto.settings_dto import (
    ComboOptionDto,
    ComboSettingDto,
)

from face3d.application.dto.ui_state_dto import (
    UiStateDto,
    UiRoute,
)

from face3d.ui.mocks.apis import (
    MockSettingsApi,
)

from face3d.composition.bootstrap import (
    build_mock_container,
)


def create_request():
    return GenerationRequestDto(
        photo_urls=("file:///photo.jpg",),
        parameters=(),
    )


# ==========================================
# Generation API
# ==========================================


def test_generation_creates_history_record():
    container = build_mock_container(
        generation_delay=0,
    )

    result = container.generation_api.start_generation(
        create_request()
    )

    assert result.status == JobStatus.DONE
    assert result.record_id is not None

    record = container.history_api.get_record(
        result.record_id
    )

    assert record is not None
    assert record.status == JobStatus.DONE

    assert record.preview_url == (
        result.preview_url
    )


def test_failed_generation_creates_history_record():
    container = build_mock_container(
        generation_delay=0,
        force_error=True,
    )

    result = container.generation_api.start_generation(
        create_request()
    )

    assert result.status == JobStatus.FAILED
    assert result.record_id is not None

    record = container.history_api.get_record(
        result.record_id
    )

    assert record is not None
    assert record.status == JobStatus.FAILED


def test_cancel_before_generation():
    container = build_mock_container(
        generation_delay=0,
    )

    cancel_event = Event()
    cancel_event.set()

    result = container.generation_api.start_generation(
        create_request(),
        cancel=cancel_event,
    )

    assert result.status == JobStatus.CANCELLED
    assert result.record_id is None

    assert not container.history_api.list_records()


def test_cancel_during_generation():
    container = build_mock_container(
        generation_delay=10,
    )

    started_waiting = Event()
    results = []

    class ObservableEvent(Event):

        def wait(self, timeout=None):
            started_waiting.set()
            return super().wait(timeout)

    cancel_event = ObservableEvent()

    def generate():
        result = container.generation_api.start_generation(
            create_request(),
            cancel=cancel_event,
        )

        results.append(result)

    thread = Thread(
        target=generate,
        daemon=True,
    )

    thread.start()

    try:
        assert started_waiting.wait(timeout=2)

        cancel_event.set()

        thread.join(timeout=2)

        assert not thread.is_alive()
        assert len(results) == 1

        assert results[0].status == (
            JobStatus.CANCELLED
        )

        assert not container.history_api.list_records()

    finally:
        cancel_event.set()
        thread.join(timeout=2)


def test_cancellation_does_not_affect_next_generation():
    container = build_mock_container(
        generation_delay=0,
    )

    first_event = Event()
    first_event.set()

    first_result = (
        container.generation_api.start_generation(
            create_request(),
            cancel=first_event,
        )
    )

    second_event = Event()

    second_result = (
        container.generation_api.start_generation(
            create_request(),
            cancel=second_event,
        )
    )

    assert first_result.status == JobStatus.CANCELLED
    assert second_result.status == JobStatus.DONE

    assert first_event.is_set()
    assert not second_event.is_set()

    assert len(
        container.history_api.list_records()
    ) == 1


def test_late_cancellation_does_not_affect_next_generation():
    container = build_mock_container(
        generation_delay=0,
    )

    first_event = Event()

    first_result = (
        container.generation_api.start_generation(
            create_request(),
            cancel=first_event,
        )
    )

    assert first_result.status == JobStatus.DONE

    # Отмена уже завершённой операции.
    first_event.set()

    second_result = (
        container.generation_api.start_generation(
            create_request(),
            cancel=Event(),
        )
    )

    assert second_result.status == JobStatus.DONE

    assert len(
        container.history_api.list_records()
    ) == 2


# ==========================================
# History API
# ==========================================


def test_history_filter():
    container = build_mock_container(
        seed_history=True,
    )

    records = container.history_api.list_records(
        HistoryFiltersDto(
            status=JobStatus.DONE,
        )
    )

    assert len(records) == 4

    assert all(
        record.status == JobStatus.DONE
        for record in records
    )


def test_history_sort_by_duration():
    container = build_mock_container(
        seed_history=True,
    )

    records = container.history_api.list_records(
        HistoryFiltersDto(
            sort=HistorySort.DURATION,
        )
    )

    durations = [
        record.duration_seconds
        for record in records
    ]

    assert durations == sorted(durations)


def test_delete_history_record():
    container = build_mock_container(
        seed_history=True,
    )

    assert container.history_api.delete_record("105")

    assert container.history_api.get_record(
        "105"
    ) is None

    assert not container.history_api.delete_record(
        "105"
    )


# ==========================================
# Settings API
# ==========================================


def test_settings_update():
    container = build_mock_container()

    items = container.settings_api.update_setting(
        "max_depth_jump",
        0.025,
    )

    setting = next(
        item
        for item in items
        if item.key == "max_depth_jump"
    )

    assert setting.value == 0.025


def test_settings_reset():
    container = build_mock_container()

    defaults = container.settings_api.get_settings()

    container.settings_api.update_setting(
        "max_depth_jump",
        0.02,
    )

    restored = container.settings_api.reset_settings()

    assert restored == defaults


def test_unknown_setting():
    container = build_mock_container()

    with pytest.raises(KeyError):
        container.settings_api.update_setting(
            "unknown",
            True,
        )


def test_invalid_combo_value():
    combo = ComboSettingDto(
        key="mode",
        title="Mode",
        options=(
            ComboOptionDto(value="one", title="One"),
            ComboOptionDto(value="two", title="Two"),
        ),
        value="one",
    )

    with pytest.raises(ValueError):
        MockSettingsApi._update_item(
            combo,
            "unknown",
        )


# ==========================================
# Preview API
# ==========================================


def test_preview_rejects_failed_record():
    container = build_mock_container(
        seed_history=True,
    )

    record = container.history_api.get_record(
        "103"
    )

    assert record is not None

    with pytest.raises(ValueError):
        container.preview_api.open_record_preview(
            record
        )


# ==========================================
# Export API
# ==========================================


def test_export_successful_record(tmp_path):
    container = build_mock_container(
        seed_history=True,
    )

    record = container.history_api.get_record(
        "105"
    )

    assert record is not None

    target = tmp_path / "model.obj"

    result = container.export_api.export_record(
        record,
        str(target),
    )

    assert result.status == ExportStatus.SUCCESS
    assert result.path == str(target)

    # Mock не создаёт настоящий OBJ-файл.
    assert not target.exists()


def test_export_failed_record():
    container = build_mock_container(
        seed_history=True,
    )

    record = container.history_api.get_record(
        "103"
    )

    assert record is not None

    result = container.export_api.export_record(
        record
    )

    assert result.status == ExportStatus.ERROR
    assert result.path is None


# ==========================================
# UI State API
# ==========================================


def test_default_ui_state():
    container = build_mock_container()

    state = container.ui_state_api.load_state()

    assert state == UiStateDto()


def test_save_and_load_ui_state():
    container = build_mock_container()

    state = UiStateDto(
        active_route=UiRoute.HISTORY,
        photo_urls=("file:///photo.jpg",),
        selected_photo_index=0,
        selected_history_id="105",
    )

    container.ui_state_api.save_state(
        state
    )

    assert container.ui_state_api.load_state() == state