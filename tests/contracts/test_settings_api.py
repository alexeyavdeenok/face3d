from __future__ import annotations

import pytest

from face3d.application.api.settings_api import SettingsApi

from face3d.application.dto.settings_dto import (
    ComboSettingDto,
    SliderSettingDto,
    SwitchSettingDto,
)


SETTING_TYPES = (
    SwitchSettingDto,
    SliderSettingDto,
    ComboSettingDto,
)


def get_setting(
    api,
    key: str,
):
    return next(
        setting
        for setting in api.get_settings()
        if setting.key == key
    )


def test_settings_api_implements_protocol(
    api_container,
):
    assert isinstance(
        api_container.settings_api,
        SettingsApi,
    )


def test_settings_returns_list(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    assert isinstance(settings, list)


def test_settings_returns_supported_dtos(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    assert all(
        isinstance(setting, SETTING_TYPES)
        for setting in settings
    )


def test_setting_keys_are_unique(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    keys = [
        setting.key
        for setting in settings
    ]

    assert len(keys) == len(set(keys))


def test_setting_keys_are_not_empty(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    assert all(
        setting.key.strip()
        for setting in settings
    )


def test_reconstruction_settings_include_depth_jump_default(
    api_container,
):
    settings = {
        setting.key: setting
        for setting in api_container.settings_api.get_settings()
    }

    assert settings["max_depth_jump"].value == 0.1
    assert {
        "mesh_stride",
        "focal_length_px",
        "hfov_deg",
        "depth_range",
        "min_face_pixels",
        "brightness",
        "contrast",
        "gamma",
    }.issubset(settings)


def test_switch_settings_have_boolean_values(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    for setting in settings:
        if isinstance(setting, SwitchSettingDto):
            assert isinstance(
                setting.value,
                bool,
            )


def test_slider_settings_have_valid_ranges(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    for setting in settings:
        if isinstance(setting, SliderSettingDto):
            assert (
                setting.minimum
                <= setting.value
                <= setting.maximum
            )


def test_combo_settings_have_valid_selected_values(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    for setting in settings:
        if isinstance(setting, ComboSettingDto):
            values = {
                option.value
                for option in setting.options
            }

            assert setting.value in values


def test_combo_option_values_are_unique(
    api_container,
):
    settings = api_container.settings_api.get_settings()

    for setting in settings:
        if isinstance(setting, ComboSettingDto):
            values = [
                option.value
                for option in setting.options
            ]

            assert len(values) == len(set(values))


def test_update_switch_setting(
    api_container,
):
    api = api_container.settings_api

    settings = [
        setting
        for setting in api.get_settings()
        if isinstance(setting, SwitchSettingDto)
    ]

    if not settings:
        pytest.skip("Switch settings are not supported")

    for setting in settings:
        new_value = not setting.value

        result = api.update_setting(
            setting.key,
            new_value,
        )

        assert isinstance(result, list)

        updated = get_setting(
            api,
            setting.key,
        )

        assert updated.value is new_value


def test_update_slider_setting(
    api_container,
):
    api = api_container.settings_api

    settings = [
        setting
        for setting in api.get_settings()
        if isinstance(setting, SliderSettingDto)
    ]

    if not settings:
        pytest.skip("Slider settings are not supported")

    for setting in settings:
        new_value = (
            setting.minimum + setting.maximum
        ) / 2

        api.update_setting(
            setting.key,
            new_value,
        )

        updated = get_setting(
            api,
            setting.key,
        )

        assert updated.value == pytest.approx(
            new_value,
        )


def test_update_combo_setting(
    api_container,
):
    api = api_container.settings_api

    settings = [
        setting
        for setting in api.get_settings()
        if isinstance(setting, ComboSettingDto)
    ]

    if not settings:
        pytest.skip("Combo settings are not supported")

    for setting in settings:
        for option in setting.options:
            api.update_setting(
                setting.key,
                option.value,
            )

            updated = get_setting(
                api,
                setting.key,
            )

            assert updated.value == option.value


def test_unknown_setting_raises_key_error(
    api_container,
):
    api = api_container.settings_api

    with pytest.raises(KeyError):
        api.update_setting(
            "__unknown_setting__",
            True,
        )


def test_invalid_switch_value_raises_value_error(
    api_container,
):
    api = api_container.settings_api

    settings = [
        setting
        for setting in api.get_settings()
        if isinstance(setting, SwitchSettingDto)
    ]

    if not settings:
        pytest.skip("Switch settings are not supported")

    for setting in settings:
        with pytest.raises(ValueError):
            api.update_setting(
                setting.key,
                "invalid",
            )


def test_invalid_slider_value_raises_value_error(
    api_container,
):
    api = api_container.settings_api

    settings = [
        setting
        for setting in api.get_settings()
        if isinstance(setting, SliderSettingDto)
    ]

    if not settings:
        pytest.skip("Slider settings are not supported")

    for setting in settings:
        with pytest.raises(ValueError):
            api.update_setting(
                setting.key,
                "invalid",
            )


def test_invalid_combo_value_raises_value_error(
    api_container,
):
    api = api_container.settings_api

    settings = [
        setting
        for setting in api.get_settings()
        if isinstance(setting, ComboSettingDto)
    ]

    if not settings:
        pytest.skip("Combo settings are not supported")

    for setting in settings:
        with pytest.raises(ValueError):
            api.update_setting(
                setting.key,
                "__invalid_option__",
            )


def test_invalid_update_preserves_settings(
    api_container,
):
    api = api_container.settings_api

    before = api.get_settings()

    with pytest.raises(KeyError):
        api.update_setting(
            "__unknown_setting__",
            True,
        )

    assert api.get_settings() == before


def test_reset_settings_restores_defaults(
    api_container,
):
    api = api_container.settings_api

    defaults = api.reset_settings()

    for setting in defaults:
        if isinstance(setting, SwitchSettingDto):
            api.update_setting(
                setting.key,
                not setting.value,
            )

        elif isinstance(setting, SliderSettingDto):
            new_value = (
                setting.minimum
                if setting.value != setting.minimum
                else setting.maximum
            )

            api.update_setting(
                setting.key,
                new_value,
            )

        elif isinstance(setting, ComboSettingDto):
            for option in setting.options:
                if option.value != setting.value:
                    api.update_setting(
                        setting.key,
                        option.value,
                    )

                    break

    restored = api.reset_settings()

    assert restored == defaults
    assert api.get_settings() == defaults


def test_reset_settings_is_idempotent(
    api_container,
):
    api = api_container.settings_api

    first = api.reset_settings()
    second = api.reset_settings()

    assert first == second


def test_settings_list_is_independent(
    api_container,
):
    api = api_container.settings_api

    original = api.get_settings()

    snapshot = api.get_settings()
    snapshot.clear()

    assert api.get_settings() == original