from datetime import date, datetime

import pytest

from face3d.domain.enums import JobStatus

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
    HistoryFiltersDto,
    HistoryFilterOptionsDto,
    HistorySort,
)

from face3d.application.dto.settings_dto import (
    SwitchSettingDto,
    SliderSettingDto,
    ComboSettingDto,
    ComboOptionDto,
)

from face3d.ui.mappers.history_mapper import (
    history_record_to_qml,
    history_options_to_qml,
    history_filters_to_qml,
    history_filters_from_qml,
    normalize_history_filters,
)

from face3d.ui.mappers.settings_mapper import (
    setting_to_qml,
    setting_value_from_qml,
    settings_to_generation_parameters,
)


# ==========================================
# History Mapper
# ==========================================


def test_history_record_to_qml():
    record = HistoryRecordDto(
        id="105",
        created_at=datetime(
            2026, 12, 17, 12, 0
        ).astimezone(),
        status=JobStatus.DONE,
        duration_seconds=14.0,
        preview_url="file:///photo.jpg",
    )

    result = history_record_to_qml(record)

    assert result["id"] == "105"
    assert result["date"] == "17.12.2026"
    assert result["status"] == "Выполнено"
    assert result["duration"] == "14с"

    assert result["imageUrl"] == (
        "file:///photo.jpg"
    )


def test_history_filter_round_trip():
    original = HistoryFiltersDto(
        status=JobStatus.DONE,
        date=date(2026, 12, 17),
        sort=HistorySort.DURATION,
    )

    qml_values = history_filters_to_qml(
        original
    )

    restored = history_filters_from_qml(
        qml_values
    )

    assert restored == original


def test_default_history_filters():
    filters = history_filters_from_qml({})

    assert filters.status is None
    assert filters.date is None
    assert filters.sort == HistorySort.NEWEST


def test_history_filter_options():
    options = HistoryFilterOptionsDto(
        statuses=(
            JobStatus.DONE,
            JobStatus.FAILED,
        ),
        dates=(
            date(2026, 12, 17),
        ),
    )

    result = history_options_to_qml(
        options
    )

    assert result["status"] == [
        "Все",
        "Выполнено",
        "Ошибка",
    ]

    assert result["date"] == [
        "Все даты",
        "17.12.2026",
    ]


def test_normalize_unavailable_filters():
    filters = HistoryFiltersDto(
        status=JobStatus.FAILED,
        date=date(2026, 12, 17),
    )

    options = HistoryFilterOptionsDto(
        statuses=(JobStatus.DONE,),
    )

    result = normalize_history_filters(
        filters,
        options,
    )

    assert result.status is None
    assert result.date is None


@pytest.mark.parametrize(
    "values",
    [
        {"status": "unknown"},
        {"date": "invalid"},
        {"sort": "unknown"},
    ],
)
def test_invalid_history_filters(values):
    with pytest.raises(ValueError):
        history_filters_from_qml(values)


# ==========================================
# Settings Mapper
# ==========================================


def create_combo():
    return ComboSettingDto(
        key="mode",
        title="Режим",
        options=(
            ComboOptionDto(
                value="mode_1",
                title="Режим 1",
            ),
            ComboOptionDto(
                value="mode_2",
                title="Режим 2",
            ),
        ),
        value="mode_1",
    )


def test_switch_to_qml():
    setting = SwitchSettingDto(
        key="detail",
        title="Детализация",
        value=True,
    )

    result = setting_to_qml(setting)

    assert result == {
        "key": "detail",
        "title": "Детализация",
        "variant": "switch",
        "checked": True,
    }


def test_slider_to_qml():
    setting = SliderSettingDto(
        key="strength",
        title="Сила",
        value=75.0,
        minimum=0.0,
        maximum=100.0,
    )

    result = setting_to_qml(setting)

    assert result["variant"] == "slider"
    assert result["sliderValue"] == 75.0
    assert result["sliderFrom"] == 0.0
    assert result["sliderTo"] == 100.0


def test_combo_to_qml():
    result = setting_to_qml(
        create_combo()
    )

    assert result["variant"] == "combo"

    assert result["options"] == [
        "Режим 1",
        "Режим 2",
    ]

    assert result["selectedIndex"] == 0


def test_combo_index_to_stable_value():
    result = setting_value_from_qml(
        create_combo(),
        1,
    )

    assert result == "mode_2"


def test_combo_title_to_stable_value():
    result = setting_value_from_qml(
        create_combo(),
        "Режим 2",
    )

    assert result == "mode_2"


def test_invalid_combo_index():
    with pytest.raises(ValueError):
        setting_value_from_qml(
            create_combo(),
            99,
        )


def test_slider_value_is_clamped():
    setting = SliderSettingDto(
        key="strength",
        title="Сила",
        value=75.0,
        minimum=0.0,
        maximum=100.0,
    )

    assert setting_value_from_qml(
        setting,
        150,
    ) == 100.0


def test_invalid_switch_value():
    setting = SwitchSettingDto(
        key="detail",
        title="Детализация",
        value=True,
    )

    with pytest.raises(ValueError):
        setting_value_from_qml(
            setting,
            "true",
        )


def test_generation_parameters():
    settings = [
        SwitchSettingDto(
            key="detail",
            title="Детализация",
            value=True,
        ),
        create_combo(),
    ]

    parameters = settings_to_generation_parameters(
        settings
    )

    assert isinstance(parameters, tuple)

    assert {
        parameter.key: parameter.value
        for parameter in parameters
    } == {
        "detail": True,
        "mode": "mode_1",
    }