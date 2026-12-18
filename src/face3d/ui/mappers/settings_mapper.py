from __future__ import annotations

from math import isfinite
from typing import Any, Sequence

from face3d.application.dto.settings_dto import (
    SettingDto,
    SettingValue,
    SwitchSettingDto,
    SliderSettingDto,
    ComboSettingDto,
)

from face3d.application.dto.generation_dto import (
    GenerationParameterDto,
)


SLIDER_STEPS = {
    "mesh_stride": 1.0,
    "max_depth_jump": 0.01,
    "focal_length_px": 10.0,
    "hfov_deg": 1.0,
    "depth_range": 0.05,
    "min_face_pixels": 10.0,
    "brightness": 0.05,
    "contrast": 0.1,
    "gamma": 0.05,
}


# ==========================================
# DTO -> QML
# ==========================================


def setting_to_qml(
    setting: SettingDto,
) -> dict[str, Any]:
    """Преобразует одну настройку в формат QML."""

    base = {
        "key": setting.key,
        "title": setting.title,
    }

    # ----------------------------------------
    # Switch
    # ----------------------------------------

    if isinstance(setting, SwitchSettingDto):
        return {
            **base,

            "variant": "switch",

            "checked": setting.value,
        }

    # ----------------------------------------
    # Slider
    # ----------------------------------------

    if isinstance(setting, SliderSettingDto):
        return {
            **base,

            "variant": "slider",

            "sliderValue": setting.value,

            "sliderFrom": setting.minimum,

            "sliderTo": setting.maximum,

            "sliderStep": SLIDER_STEPS.get(setting.key, 0.0),
        }

    # ----------------------------------------
    # ComboBox
    # ----------------------------------------

    if isinstance(setting, ComboSettingDto):
        selected_index = next(
            index
            for index, option in enumerate(
                setting.options
            )
            if option.value == setting.value
        )

        return {
            **base,

            "variant": "combo",

            "options": [
                option.title
                for option in setting.options
            ],

            "selectedIndex": selected_index,
        }

    raise TypeError(
        f"Unsupported setting type: "
        f"{type(setting).__name__}"
    )


def settings_to_qml(
    settings: Sequence[SettingDto],
) -> list[dict[str, Any]]:
    """Преобразует список настроек в формат QML."""

    return [
        setting_to_qml(setting)
        for setting in settings
    ]


# ==========================================
# QML -> DTO
# ==========================================


def setting_value_from_qml(
    setting: SettingDto,
    value: Any,
) -> SettingValue:
    """Преобразует значение QML в значение Application API."""

    # ----------------------------------------
    # Switch
    # ----------------------------------------

    if isinstance(setting, SwitchSettingDto):
        if not isinstance(value, bool):
            raise ValueError(
                f"Настройка {setting.key} "
                "ожидает логическое значение."
            )

        return value

    # ----------------------------------------
    # Slider
    # ----------------------------------------

    if isinstance(setting, SliderSettingDto):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
        ):
            raise ValueError(
                f"Настройка {setting.key} "
                "ожидает числовое значение."
            )

        numeric_value = float(value)

        if not isfinite(numeric_value):
            raise ValueError(
                f"Настройка {setting.key} "
                "ожидает конечное число."
            )

        return max(
            setting.minimum,
            min(
                setting.maximum,
                numeric_value,
            ),
        )

    # ----------------------------------------
    # ComboBox
    # ----------------------------------------

    if isinstance(setting, ComboSettingDto):

        # QML может передать индекс выбранной опции.
        if type(value) is int:
            if not 0 <= value < len(setting.options):
                raise ValueError(
                    f"Некорректный индекс настройки "
                    f"{setting.key}: {value}"
                )

            return setting.options[value].value

        # Поддерживаем также стабильное значение
        # или отображаемое название опции.
        if isinstance(value, str):

            for option in setting.options:
                if option.value == value:
                    return option.value

            matching_options = [
                option
                for option in setting.options
                if option.title == value
            ]

            if len(matching_options) == 1:
                return matching_options[0].value

        raise ValueError(
            f"Недопустимое значение настройки "
            f"{setting.key}: {value}"
        )

    raise TypeError(
        f"Unsupported setting type: "
        f"{type(setting).__name__}"
    )


# ==========================================
# Параметры генерации
# ==========================================


def settings_to_generation_parameters(
    settings: Sequence[SettingDto],
) -> tuple[GenerationParameterDto, ...]:
    """Создаёт неизменяемый снимок параметров генерации."""

    return tuple(
        GenerationParameterDto(
            key=setting.key,
            value=setting.value,
        )
        for setting in settings
    )