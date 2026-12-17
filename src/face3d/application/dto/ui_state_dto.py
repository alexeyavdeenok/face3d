from dataclasses import dataclass
from enum import Enum


class UiRoute(str, Enum):
    RECONSTRUCTION = "reconstruction"
    HISTORY = "history"


@dataclass(frozen=True, slots=True)
class UiStateDto:
    active_route: UiRoute = UiRoute.RECONSTRUCTION
    selected_photo_index: int = -1
    selected_history_id: str | None = None
    photo_urls: tuple[str, ...] = ()