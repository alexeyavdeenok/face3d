from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from decimal import Decimal, ROUND_HALF_UP
from math import isfinite

from face3d.application.dto.settings_dto import (
    ComboSettingDto,
    SettingDto,
    SettingValue,
    SliderSettingDto,
    SwitchSettingDto,
)


def normalize_value(item: SettingDto, value: SettingValue) -> SettingValue:
    """Проверяет тип и приводит число к ближайшему допустимому шагу."""
    if isinstance(item, SwitchSettingDto):
        if not isinstance(value, bool):
            raise ValueError(f"{item.key}: ожидается логическое значение.")
        return value

    if isinstance(item, ComboSettingDto):
        if not isinstance(value, str) or not any(
            option.value == value for option in item.options
        ):
            raise ValueError(f"{item.key}: неизвестный вариант.")
        return value

    if isinstance(item, SliderSettingDto):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
        ):
            raise ValueError(f"{item.key}: ожидается конечное число.")

        number = min(item.maximum, max(item.minimum, float(value)))
        if item.step == 0 or number in (item.minimum, item.maximum):
            return float(number)

        # Шаг отсчитывается от минимума. Исключаем артефакты вида 1.1500000000000001.
        start = Decimal(str(item.minimum))
        step = Decimal(str(item.step))
        count = (Decimal(str(number)) - start) / step
        rounded = start + step * count.to_integral_value(rounding=ROUND_HALF_UP)
        return min(float(item.maximum), float(rounded))

    raise TypeError(f"Неизвестный тип настройки: {type(item).__name__}")


class LocalSettingsApi:
    """Реализация SettingsApi для одного сеанса. Хранит только состояние панели."""

    def __init__(self, defaults: Sequence[SettingDto]) -> None:
        self._defaults = {item.key: item for item in defaults}
        if len(self._defaults) != len(defaults):
            raise ValueError("Ключи настроек должны быть уникальными.")
        self._items = self._defaults.copy()

    def get_settings(self) -> list[SettingDto]:
        return list(self._items.values())

    def update_setting(self, key: str, value: SettingValue) -> list[SettingDto]:
        item = self._items[key]
        normalized = normalize_value(item, value)
        self._items[key] = replace(item, value=normalized)
        return self.get_settings()

    def reset_settings(self) -> list[SettingDto]:
        self._items = self._defaults.copy()
        return self.get_settings()