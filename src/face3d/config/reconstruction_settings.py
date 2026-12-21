from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, fields, replace
from enum import Enum
from pathlib import Path
from typing import get_args, get_type_hints

from face3d.application.dto.generation_dto import GenerationParameterDto
from face3d.application.dto.settings_dto import (
    ComboOptionDto,
    ComboSettingDto,
    SettingDto,
    SettingValue,
    SliderSettingDto,
    SwitchSettingDto,
)
from face3d.application.services.local_settings_api import normalize_value
from face3d.domain.models import ReconstructionConfig


DEFAULT_PATH = Path(__file__).with_name("reconstruction_settings.json")


@dataclass(frozen=True, slots=True)
class _Binding:
    setting: SettingDto
    field_type: type
    auto: float | None = None

    def convert(self, value: SettingValue):
        normalized = normalize_value(self.setting, value)
        if self.auto is not None and normalized == self.auto:
            return None
        return self.field_type(normalized)


class ReconstructionSettings:
    """Общее описание параметров панели и преобразования запроса в конфигурацию."""

    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        try:
            rows = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Ошибка чтения настроек {path.name}: {exc}") from exc
        if not isinstance(rows, list):
            raise ValueError(f"{path.name}: ожидается список настроек.")

        defaults = ReconstructionConfig()
        types = get_type_hints(ReconstructionConfig)
        allowed = {field.name for field in fields(defaults) if field.init}
        self._bindings: dict[str, _Binding] = {}

        for index, row in enumerate(rows, start=1):
            if not isinstance(row, dict):
                raise ValueError(f"{path.name}, элемент {index}: ожидается объект.")
            key = row.get("key")
            if not isinstance(key, str) or key not in allowed:
                raise ValueError(f"{path.name}: неизвестное поле модели {key!r}.")
            if key in self._bindings:
                raise ValueError(f"{path.name}: повторяется ключ {key}.")
            try:
                binding = _make_binding(row, types[key], getattr(defaults, key))
                # Проверяем границы через правила самой модели, без копии правил в UI.
                item = binding.setting
                if isinstance(item, SliderSettingDto):
                    for endpoint in (item.minimum, item.maximum):
                        replace(defaults, **{key: binding.convert(endpoint)})
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"{path.name}, {key}: {exc}") from exc
            self._bindings[key] = binding

        self.defaults = tuple(b.setting for b in self._bindings.values())
        # Проверяем также ограничения самой модели до запуска реконструкции.
        self.build_config(())

    def build_config(
        self, parameters: Sequence[GenerationParameterDto]
    ) -> ReconstructionConfig:
        """Читает только снимок параметров запроса, без обращения к состоянию UI."""
        values: dict[str, SettingValue] = {}
        for parameter in parameters:
            key = parameter.key
            if key in values:
                raise ValueError(f"Повторяется параметр реконструкции: {key}")
            if key not in self._bindings:
                raise ValueError(f"Неизвестный параметр реконструкции: {key}")
            item = self._bindings[key].setting
            value = parameter.value
            if isinstance(item, SliderSettingDto) and isinstance(value, (int, float)):
                if not item.minimum <= value <= item.maximum:
                    raise ValueError(f"{key}: значение вне диапазона.")
            values[key] = value

        arguments = {
            key: binding.convert(values.get(key, binding.setting.value))
            for key, binding in self._bindings.items()
        }
        return ReconstructionConfig(**arguments)


def _make_binding(row: dict, hint: object, default: object) -> _Binding:
    key = row["key"]
    title = row["title"]
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Нужно непустое название.")

    # Поддерживаем и float | None, и Optional[float].
    args = get_args(hint)
    optional = type(None) in args
    kind = hint
    if optional and len(args) == 2:
        kind = next(arg for arg in args if arg is not type(None))
    if not isinstance(kind, type):
        raise ValueError("Неподдерживаемый тип поля модели.")

    shared = {"key", "title", "default"}
    auto = row.get("auto")
    if "auto" in row and (not optional or kind not in (int, float)):
        raise ValueError("Автоматический режим доступен для необязательных чисел.")
    value = row.get("default", default if default is not None else auto)

    if kind in (float, int):
        _check_keys(row, shared | {"minimum", "maximum", "step", "auto"})
        item = SliderSettingDto(
            key=key,
            title=title,
            value=value,
            minimum=row["minimum"],
            maximum=row["maximum"],
            step=row["step"],
        )
        if kind is int and (
            item.step < 1
            or not all(
                float(n).is_integer() for n in (item.minimum, item.maximum, item.step)
            )
        ):
            raise ValueError("Для целого параметра нужны целые границы и шаг от 1.")
        if normalize_value(item, value) != value:
            raise ValueError("Значение по умолчанию не соответствует шагу.")
        if "auto" in row and (auto is None or normalize_value(item, auto) != auto):
            raise ValueError("Значение автоматического режима недоступно.")
        return _Binding(item, kind, auto)

    if kind is bool:
        _check_keys(row, shared)
        if not isinstance(value, bool):
            raise ValueError("Переключателю требуется true или false.")
        return _Binding(SwitchSettingDto(key, title, value), kind)

    if kind is str or issubclass(kind, Enum):
        _check_keys(row, shared | {"options"})
        options = row["options"]
        if not isinstance(options, dict) or not options:
            raise ValueError("Нужен непустой словарь вариантов.")
        for code, label in options.items():
            if not isinstance(label, str) or not label.strip():
                raise ValueError("Не задано название варианта.")
            kind(code)  # Для Enum проверяем все варианты, включая невыбранные.
        return _Binding(
            ComboSettingDto(
                key, title,
                tuple(ComboOptionDto(code, label) for code, label in options.items()),
                value.value if isinstance(value, Enum) else value,
            ),
            kind,
        )

    raise ValueError(f"Неподдерживаемый тип поля: {kind.__name__}")


def _check_keys(row: dict, allowed: set[str]) -> None:
    extra = set(row) - allowed
    if extra:
        raise ValueError(f"Неизвестные свойства: {', '.join(sorted(extra))}")