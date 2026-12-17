from dataclasses import dataclass, field
from typing import Any

@dataclass
class HistoryScreenStore:
    rows: list[dict[str, Any]] = field(default_factory=list)
    options: dict[str, list[str]] = field(default_factory=dict)
    filters: dict[str, str] = field(default_factory=dict)
    selected_id: str | None = None

    @property
    def selected_index(self) -> int:
        return next((i for i, row in enumerate(self.rows)
                     if str(row['id']) == self.selected_id), -1)

    @property
    def selected_record(self):
        i = self.selected_index
        return self.rows[i] if i >= 0 else None
