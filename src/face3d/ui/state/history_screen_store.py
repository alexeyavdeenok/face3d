from dataclasses import dataclass, field

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
    HistoryFiltersDto,
    HistoryFilterOptionsDto,
)


@dataclass
class HistoryScreenStore:
    rows: list[HistoryRecordDto] = field(
        default_factory=list
    )

    options: HistoryFilterOptionsDto = field(
        default_factory=HistoryFilterOptionsDto
    )

    filters: HistoryFiltersDto = field(
        default_factory=HistoryFiltersDto
    )

    selected_id: str | None = None

    @property
    def selected_index(self) -> int:
        return next(
            (
                index
                for index, record in enumerate(self.rows)
                if record.id == self.selected_id
            ),
            -1,
        )

    @property
    def selected_record(self) -> HistoryRecordDto | None:
        index = self.selected_index

        if index < 0:
            return None

        return self.rows[index]