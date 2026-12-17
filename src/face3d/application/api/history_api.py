from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class HistoryApi(Protocol):

    def list_records(
        self,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        ...

    def get_filter_options(
        self,
    ) -> dict[str, list[str]]:
        ...

    def get_record(
        self,
        record_id: str,
    ) -> dict[str, Any] | None:
        ...

    def delete_record(
        self,
        record_id: str,
    ) -> bool:
        ...