from __future__ import annotations

from dataclasses import replace

from face3d.application.api.ui_state_api import UiStateApi

from face3d.application.dto.ui_state_dto import (
    UiRoute,
    UiStateDto,
)


def test_ui_state_api_implements_protocol(
    api_container,
):
    assert isinstance(
        api_container.ui_state_api,
        UiStateApi,
    )


def test_load_state_returns_dto(
    api_container,
):
    state = api_container.ui_state_api.load_state()

    assert isinstance(
        state,
        UiStateDto,
    )


def test_save_and_load_state(
    api_container,
    photo_url,
):
    api = api_container.ui_state_api

    state = UiStateDto(
        active_route=UiRoute.HISTORY,
        selected_photo_index=0,
        selected_history_id="123",
        photo_urls=(photo_url,),
    )

    api.save_state(state)

    assert api.load_state() == state


def test_save_reconstruction_route(
    api_container,
):
    api = api_container.ui_state_api

    state = UiStateDto(
        active_route=UiRoute.RECONSTRUCTION,
    )

    api.save_state(state)

    loaded = api.load_state()

    assert loaded.active_route == (
        UiRoute.RECONSTRUCTION
    )


def test_save_history_route(
    api_container,
):
    api = api_container.ui_state_api

    state = UiStateDto(
        active_route=UiRoute.HISTORY,
    )

    api.save_state(state)

    loaded = api.load_state()

    assert loaded.active_route == UiRoute.HISTORY


def test_save_selected_photo(
    api_container,
    photo_url,
):
    api = api_container.ui_state_api

    state = UiStateDto(
        photo_urls=(photo_url,),
        selected_photo_index=0,
    )

    api.save_state(state)

    loaded = api.load_state()

    assert loaded.selected_photo_index == 0
    assert loaded.photo_urls == (photo_url,)


def test_save_selected_history_record(
    api_container,
    completed_record,
):
    api = api_container.ui_state_api

    state = UiStateDto(
        selected_history_id=completed_record.id,
    )

    api.save_state(state)

    loaded = api.load_state()

    assert loaded.selected_history_id == (
        completed_record.id
    )


def test_save_empty_state(
    api_container,
):
    api = api_container.ui_state_api

    state = UiStateDto()

    api.save_state(state)

    assert api.load_state() == state


def test_new_state_replaces_previous_state(
    api_container,
    photo_url,
):
    api = api_container.ui_state_api

    first = UiStateDto(
        active_route=UiRoute.HISTORY,
        photo_urls=(photo_url,),
        selected_photo_index=0,
        selected_history_id="123",
    )

    second = UiStateDto()

    api.save_state(first)
    api.save_state(second)

    assert api.load_state() == second


def test_modified_state_requires_explicit_save(
    api_container,
):
    api = api_container.ui_state_api

    original = UiStateDto(
        active_route=UiRoute.RECONSTRUCTION,
    )

    api.save_state(original)

    modified = replace(
        api.load_state(),
        active_route=UiRoute.HISTORY,
    )

    assert api.load_state() == original

    api.save_state(modified)

    assert api.load_state() == modified