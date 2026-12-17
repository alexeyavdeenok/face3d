from typing import Any, Protocol, TypedDict, runtime_checkable


class ExportResult(TypedDict):
    record_id: str
    path: str
    status: str


@runtime_checkable
class ExportApi(Protocol):

    def export_record(
        self,
        record: dict[str, Any],
        target_path: str | None = None,
    ) -> ExportResult:
        ...