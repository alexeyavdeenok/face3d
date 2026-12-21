from dataclasses import dataclass
from math import isfinite
from typing import TypeAlias


SettingValue: TypeAlias = bool | int | float | str


@dataclass(frozen=True, slots=True)
class SwitchSettingDto:
    key: str
    title: str
    value: bool


@dataclass(frozen=True, slots=True)
class SliderSettingDto:
    key: str
    title: str
    value: float
    minimum: float
    maximum: float
    step: float = 0.0

    def __post_init__(self) -> None:
        for number in (self.value, self.minimum, self.maximum, self.step):
            if (
                isinstance(number, bool)
                or not isinstance(number, (int, float))
                or not isfinite(number)
            ):
                raise ValueError(f"{self.key}: ожидается конечное число.")
        if self.step < 0:
            raise ValueError(f"{self.key}: шаг не может быть отрицательным.")

        if self.minimum > self.maximum:
            raise ValueError(
                "Minimum cannot exceed maximum"
            )

        if not self.minimum <= self.value <= self.maximum:
            raise ValueError(
                "Slider value is outside the allowed range"
            )


@dataclass(frozen=True, slots=True)
class ComboOptionDto:
    value: str
    title: str


@dataclass(frozen=True, slots=True)
class ComboSettingDto:
    key: str
    title: str
    options: tuple[ComboOptionDto, ...]
    value: str

    def __post_init__(self) -> None:
        values = tuple(
            option.value
            for option in self.options
        )

        if len(values) != len(set(values)):
            raise ValueError("Duplicate option values")

        if self.value not in values:
            raise ValueError("Invalid selected option")


SettingDto: TypeAlias = (
    SwitchSettingDto
    | SliderSettingDto
    | ComboSettingDto
)