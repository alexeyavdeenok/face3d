from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

import pytest

from face3d.domain.enums import JobStatus

from face3d.application.dto.generation_dto import (
    CropRectDto,
    GenerationRequestDto,
    GenerationResultDto,
    GenerationParameterDto,
)

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
    HistoryFiltersDto,
    HistorySort,
)

from face3d.application.dto.settings_dto import (
    SliderSettingDto,
    ComboSettingDto,
    ComboOptionDto,
)

from face3d.application.dto.ui_state_dto import (
    UiStateDto,
    UiRoute,
)


# ==========================================
# Generation DTO
# ==========================================


def test_generation_request_is_immutable():
    request = GenerationRequestDto(
        photo_urls=("photo",),
        parameters=(),
    )

    with pytest.raises(FrozenInstanceError):
        setattr(
            request,
            "photo_urls",
            (),
        )


def test_generation_parameters_are_immutable():
    parameter = GenerationParameterDto(
        key="strength",
        value=75.0,
    )

    with pytest.raises(FrozenInstanceError):
        setattr(
            parameter,
            "value",
            20.0,
        )


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.DONE,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    ],
)
def test_terminal_generation_status(status):
    result = GenerationResultDto(
        status=status,
    )

    assert result.status == status


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.PENDING,
        JobStatus.RUNNING,
    ],
)
def test_non_terminal_generation_status_rejected(status):
    with pytest.raises(ValueError):
        GenerationResultDto(
            status=status,
        )


# ==========================================
# Crop DTO
# ==========================================


def test_valid_crop_rectangle():
    rect = CropRectDto(
        x=0.1,
        y=0.1,
        width=0.8,
        height=0.8,
    )

    assert rect.width == 0.8
    assert rect.height == 0.8


@pytest.mark.parametrize(
    ("x", "y", "width", "height"),
    [
        (-0.1, 0.0, 0.5, 0.5),
        (0.0, -0.1, 0.5, 0.5),
        (0.0, 0.0, 0.0, 0.5),
        (0.0, 0.0, 0.5, 0.0),
        (0.8, 0.0, 0.5, 0.5),
        (0.0, 0.8, 0.5, 0.5),
    ],
)
def test_invalid_crop_rectangle(
    x,
    y,
    width,
    height,
):
    with pytest.raises(ValueError):
        CropRectDto(
            x=x,
            y=y,
            width=width,
            height=height,
        )


# ==========================================
# Settings DTO
# ==========================================


def test_slider_value_outside_range():
    with pytest.raises(ValueError):
        SliderSettingDto(
            key="strength",
            title="Сила",
            value=150.0,
            minimum=0.0,
            maximum=100.0,
        )


def test_invalid_slider_range():
    with pytest.raises(ValueError):
        SliderSettingDto(
            key="strength",
            title="Сила",
            value=50.0,
            minimum=100.0,
            maximum=0.0,
        )


def test_combo_rejects_unknown_value():
    with pytest.raises(ValueError):
        ComboSettingDto(
            key="mode",
            title="Режим",
            options=(
                ComboOptionDto(
                    value="mode_1",
                    title="Режим 1",
                ),
            ),
            value="unknown",
        )


def test_combo_rejects_duplicate_values():
    with pytest.raises(ValueError):
        ComboSettingDto(
            key="mode",
            title="Режим",
            options=(
                ComboOptionDto(
                    value="mode_1",
                    title="Режим 1",
                ),
                ComboOptionDto(
                    value="mode_1",
                    title="Режим 2",
                ),
            ),
            value="mode_1",
        )


# ==========================================
# History DTO
# ==========================================


def test_history_record_is_immutable():
    record = HistoryRecordDto(
        id="105",
        created_at=datetime.now(timezone.utc),
        status=JobStatus.DONE,
        duration_seconds=10.0,
    )

    with pytest.raises(FrozenInstanceError):
        setattr(
            record,
            "status",
            JobStatus.FAILED,
        )


def test_default_history_filters():
    filters = HistoryFiltersDto()

    assert filters.status is None
    assert filters.date is None
    assert filters.sort == HistorySort.NEWEST


# ==========================================
# UI State DTO
# ==========================================


def test_default_ui_state():
    state = UiStateDto()

    assert state.active_route == UiRoute.RECONSTRUCTION
    assert state.selected_photo_index == -1
    assert state.selected_history_id is None
    assert state.photo_urls == ()


def test_ui_state_is_immutable():
    state = UiStateDto()

    with pytest.raises(FrozenInstanceError):
        setattr(
            state,
            "active_route",
            UiRoute.HISTORY,
        )