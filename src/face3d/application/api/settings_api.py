from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class SettingsApi(Protocol):

    def get_settings(self) -> list[dict[str, Any]]:
        ...

    def update_setting(
        self,
        key: str,
        value: Any,
    ) -> list[dict[str, Any]]:
        ...

    def reset_settings(self) -> list[dict[str, Any]]:
        ...