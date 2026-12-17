from dataclasses import dataclass

from face3d.domain.enums import JobStatus

from face3d.application.dto.settings_dto import SettingValue


@dataclass(frozen=True, slots=True)
class GenerationParameterDto:
    key: str
    value: SettingValue


@dataclass(frozen=True, slots=True)
class GenerationRequestDto:
    photo_urls: tuple[str, ...]
    parameters: tuple[GenerationParameterDto, ...]


@dataclass(frozen=True, slots=True)
class CropRectDto:
    x: float
    y: float
    width: float
    height: float

    def __post_init__(self) -> None:
        if not 0 <= self.x <= 1:
            raise ValueError("Invalid crop x")

        if not 0 <= self.y <= 1:
            raise ValueError("Invalid crop y")

        if not 0 < self.width <= 1:
            raise ValueError("Invalid crop width")

        if not 0 < self.height <= 1:
            raise ValueError("Invalid crop height")

        if self.x + self.width > 1.000001:
            raise ValueError("Crop exceeds image width")

        if self.y + self.height > 1.000001:
            raise ValueError("Crop exceeds image height")


@dataclass(frozen=True, slots=True)
class GenerationResultDto:
    status: JobStatus
    record_id: str | None = None
    info_text: str = ""
    preview_url: str | None = None
    model_path: str | None = None
    error_code: str | None = None

    def __post_init__(self) -> None:
        if self.status not in (
            JobStatus.DONE,
            JobStatus.FAILED,
            JobStatus.CANCELLED,
        ):
            raise ValueError(
                "Generation result must have a terminal status"
            )