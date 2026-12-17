from typing import Any, Literal, Protocol, TypedDict, runtime_checkable


class GenerationResult(TypedDict):
    status: Literal["success", "error", "cancelled"]
    record_id: str | None
    info_text: str
    preview_url: str | None
    model_path: str | None
    error_code: str | None


@runtime_checkable
class GenerationApi(Protocol):

    def add_photos(
        self,
        current_photos: list[str],
        new_sources: list[str],
    ) -> list[str]:
        ...

    def remove_photo(
        self,
        current_photos: list[str],
        target: str,
    ) -> list[str]:
        ...

    def crop_photo(
        self,
        target: str,
        crop_rect: dict[str, float] | None = None,
    ) -> str:
        ...

    def start_generation(
        self,
        photo_urls: list[str],
        settings: list[dict[str, Any]],
    ) -> GenerationResult:
        ...

    def cancel_generation(self) -> None:
        ...