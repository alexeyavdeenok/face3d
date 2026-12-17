from typing import Protocol, runtime_checkable

from face3d.application.dto.settings_dto import (
    SettingDto,
    SettingValue,
)


@runtime_checkable
class SettingsApi(Protocol):
    """Контракт управления параметрами реконструкции."""

    def get_settings(self) -> list[SettingDto]:
        """Возвращает актуальный набор настроек."""
        ...

    def update_setting(
        self,
        key: str,
        value: SettingValue,
    ) -> list[SettingDto]:
        """Обновляет настройку по её стабильному ключу.

        Возвращает полный актуальный набор настроек.

        Для переключателя используется bool.
        Для слайдера используется числовое значение.
        Для списка используется стабильное значение опции.

        Raises:
            KeyError: настройка не существует.
            ValueError: недопустимое значение.
        """
        ...

    def reset_settings(self) -> list[SettingDto]:
        """Восстанавливает настройки по умолчанию."""
        ...