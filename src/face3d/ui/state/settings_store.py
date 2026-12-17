from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SettingsStore:
    items: list[dict[str, Any]] = field(default_factory=list)

    def set_items(
        self,
        items: list[dict[str, Any]],
    ) -> None:
        self.items = deepcopy(items)

    def snapshot(self) -> list[dict[str, Any]]:
        return deepcopy(self.items)

    def get_item(
        self,
        key: str,
    ) -> dict[str, Any] | None:
        for item in self.items:
            if item.get("key") == key:
                return deepcopy(item)

        return None