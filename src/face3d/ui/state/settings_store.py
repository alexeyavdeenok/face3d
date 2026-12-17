from __future__ import annotations

from dataclasses import dataclass, field

from face3d.application.dto.settings_dto import SettingDto


@dataclass
class SettingsStore:
    items: list[SettingDto] = field(default_factory=list)

    def set_items(
        self,
        items: list[SettingDto],
    ) -> None:
        self.items = list(items)

    def snapshot(self) -> list[SettingDto]:
        return list(self.items)

    def get_item(
        self,
        key: str,
    ) -> SettingDto | None:
        for item in self.items:
            if item.key == key:
                return item

        return None