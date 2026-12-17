from dataclasses import dataclass
from enum import Enum


class ExportStatus(str, Enum):
    SUCCESS = "ok"
    ERROR = "error"
    CANCELLED = "cancelled"


@dataclass(frozen=True, slots=True)
class ExportResultDto:
    record_id: str
    path: str | None
    status: ExportStatus
    error_code: str | None = None
    info_text: str = ""