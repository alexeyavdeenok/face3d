from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class PreviewApi(Protocol):

    def open_photo_preview(
        self,
        photo_url: str,
    ) -> None:
        ...

    def open_record_preview(
        self,
        record: dict[str, Any],
    ) -> None:
        ...