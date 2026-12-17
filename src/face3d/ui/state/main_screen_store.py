from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from face3d.application.api.generation_api import GenerationResult


class GenerationStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    ERROR = "error"
    CANCELLED = "cancelled"


@dataclass
class MainScreenStore:
    photo_urls: list[str] = field(default_factory=list)
    selected_photo_index: int = -1

    status: GenerationStatus = GenerationStatus.IDLE
    result: GenerationResult | None = None

    lightbox_open: bool = False
    crop_mode: bool = False

    @property
    def has_photos(self) -> bool:
        return bool(self.photo_urls)

    @property
    def is_running(self) -> bool:
        return self.status == GenerationStatus.RUNNING

    @property
    def can_generate(self) -> bool:
        return self.has_photos and not self.is_running

    @property
    def selected_photo(self) -> str | None:
        index = self.selected_photo_index

        if 0 <= index < len(self.photo_urls):
            return self.photo_urls[index]

        return None

    def set_photos(self, photos: list[str]) -> None:
        selected = self.selected_photo

        self.photo_urls = list(photos)

        if not self.photo_urls:
            self.selected_photo_index = -1
            self.close_lightbox()

        elif selected in self.photo_urls:
            self.selected_photo_index = self.photo_urls.index(selected)

        else:
            self.selected_photo_index = max(
                0,
                min(
                    self.selected_photo_index,
                    len(self.photo_urls) - 1,
                ),
            )

    def select_photo(self, index: int) -> bool:
        if not 0 <= index < len(self.photo_urls):
            return False

        self.selected_photo_index = index
        return True

    def open_lightbox(self, index: int) -> bool:
        if self.is_running:
            return False

        if not self.select_photo(index):
            return False

        self.lightbox_open = True
        self.crop_mode = False

        return True

    def close_lightbox(self) -> None:
        self.lightbox_open = False
        self.crop_mode = False

    def begin_generation(self) -> None:
        if not self.can_generate:
            raise RuntimeError("Generation is unavailable")

        self.close_lightbox()
        self.status = GenerationStatus.RUNNING
        self.result = None

    def finish_generation(
        self,
        result: GenerationResult,
    ) -> None:
        status = GenerationStatus(result["status"])

        self.result = dict(result)
        self.status = status

    def clear_result(self) -> None:
        if self.is_running:
            raise RuntimeError("Generation is running")

        self.result = None
        self.status = GenerationStatus.IDLE