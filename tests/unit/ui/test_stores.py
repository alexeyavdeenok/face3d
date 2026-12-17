from datetime import datetime, timezone

import pytest

from face3d.domain.enums import JobStatus

from face3d.application.dto.generation_dto import (
    GenerationResultDto,
)

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
)

from face3d.application.dto.settings_dto import (
    SwitchSettingDto,
)

from face3d.ui.state.main_screen_store import (
    MainScreenStore,
    GenerationStatus,
)

from face3d.ui.state.settings_store import (
    SettingsStore,
)

from face3d.ui.state.history_screen_store import (
    HistoryScreenStore,
)


# ==========================================
# MainScreenStore
# ==========================================


def test_initial_screen_state():
    store = MainScreenStore()

    assert not store.has_photos
    assert not store.can_generate
    assert not store.is_running
    assert store.selected_photo is None
    assert store.status == GenerationStatus.IDLE


def test_set_photos():
    store = MainScreenStore()

    store.set_photos([
        "file:///photo.jpg",
    ])

    assert store.has_photos
    assert store.can_generate
    assert store.selected_photo_index == 0


def test_selection_preserved_after_reordering():
    store = MainScreenStore()

    store.set_photos([
        "first",
        "second",
    ])

    store.select_photo(1)

    store.set_photos([
        "second",
        "first",
    ])

    assert store.selected_photo == "second"
    assert store.selected_photo_index == 0


def test_remove_all_photos_closes_lightbox():
    store = MainScreenStore()

    store.set_photos(["photo"])
    store.open_lightbox(0)

    store.set_photos([])

    assert store.selected_photo_index == -1
    assert not store.lightbox_open
    assert not store.crop_mode


def test_begin_generation():
    store = MainScreenStore()

    store.set_photos(["photo"])
    store.open_lightbox(0)

    store.begin_generation()

    assert store.is_running
    assert not store.can_generate
    assert not store.lightbox_open


def test_begin_generation_without_photos():
    store = MainScreenStore()

    with pytest.raises(RuntimeError):
        store.begin_generation()


@pytest.mark.parametrize(
    ("job_status", "screen_status"),
    [
        (
            JobStatus.DONE,
            GenerationStatus.SUCCESS,
        ),
        (
            JobStatus.FAILED,
            GenerationStatus.ERROR,
        ),
        (
            JobStatus.CANCELLED,
            GenerationStatus.CANCELLED,
        ),
    ],
)
def test_finish_generation(
    job_status,
    screen_status,
):
    store = MainScreenStore()

    store.set_photos(["photo"])
    store.begin_generation()

    result = GenerationResultDto(
        status=job_status,
    )

    store.finish_generation(result)

    assert store.status == screen_status
    assert store.result == result
    assert not store.is_running


def test_cannot_clear_running_generation():
    store = MainScreenStore()

    store.set_photos(["photo"])
    store.begin_generation()

    with pytest.raises(RuntimeError):
        store.clear_result()


def test_clear_result_preserves_photos():
    store = MainScreenStore()

    store.set_photos(["photo"])
    store.begin_generation()

    store.finish_generation(
        GenerationResultDto(
            status=JobStatus.DONE,
        )
    )

    store.clear_result()

    assert store.result is None
    assert store.status == GenerationStatus.IDLE
    assert store.photo_urls == ["photo"]


# ==========================================
# SettingsStore
# ==========================================


def test_settings_snapshot_is_independent():
    store = SettingsStore()

    store.set_items([
        SwitchSettingDto(
            key="detail",
            title="Детализация",
            value=True,
        ),
    ])

    snapshot = store.snapshot()

    snapshot.clear()

    assert len(store.items) == 1


def test_get_setting_by_key():
    store = SettingsStore()

    item = SwitchSettingDto(
        key="detail",
        title="Детализация",
        value=True,
    )

    store.set_items([item])

    assert store.get_item("detail") == item
    assert store.get_item("unknown") is None


# ==========================================
# HistoryScreenStore
# ==========================================


def create_record(record_id):
    return HistoryRecordDto(
        id=record_id,
        created_at=datetime.now(timezone.utc),
        status=JobStatus.DONE,
        duration_seconds=10.0,
    )


def test_history_selection_by_id():
    store = HistoryScreenStore(
        rows=[
            create_record("1"),
            create_record("2"),
        ],
        selected_id="2",
    )

    assert store.selected_index == 1
    assert store.selected_record is not None
    assert store.selected_record.id == "2"


def test_history_selection_survives_sorting():
    store = HistoryScreenStore(
        rows=[
            create_record("1"),
            create_record("2"),
        ],
        selected_id="2",
    )

    store.rows.reverse()

    assert store.selected_index == 0
    assert store.selected_record is not None
    assert store.selected_record.id == "2"


def test_history_missing_selection():
    store = HistoryScreenStore(
        selected_id="missing",
    )

    assert store.selected_index == -1
    assert store.selected_record is None