from dataclasses import dataclass
from datetime import date as Date
from datetime import datetime
from enum import Enum

from face3d.domain.enums import JobStatus


class HistorySort(str, Enum):
    NEWEST = "newest"
    OLDEST = "oldest"
    DURATION = "duration"


@dataclass(frozen=True, slots=True)
class HistoryRecordDto:
    id: str
    created_at: datetime
    status: JobStatus
    duration_seconds: float
    preview_url: str | None = None
    model_path: str | None = None
    info_text: str = ""


@dataclass(frozen=True, slots=True)
class HistoryFiltersDto:
    status: JobStatus | None = None
    date: Date | None = None
    sort: HistorySort = HistorySort.NEWEST


@dataclass(frozen=True, slots=True)
class HistoryFilterOptionsDto:
    statuses: tuple[JobStatus, ...] = ()
    dates: tuple[Date, ...] = ()
    sorts: tuple[HistorySort, ...] = (
        HistorySort.NEWEST,
        HistorySort.OLDEST,
        HistorySort.DURATION,
    )