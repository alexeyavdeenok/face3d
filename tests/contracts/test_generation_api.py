from __future__ import annotations

from threading import Event

from face3d.application.api.generation_api import GenerationApi

from face3d.application.dto.generation_dto import (
    CropRectDto,
    GenerationResultDto,
)

from face3d.domain.enums import JobStatus


def test_generation_api_implements_protocol(
    api_container,
):
    assert isinstance(
        api_container.generation_api,
        GenerationApi,
    )


def test_add_photos(
    api_container,
    photo_url,
):
    api = api_container.generation_api

    result = api.add_photos(
        current_photos=[],
        new_sources=[photo_url],
    )

    assert result == [photo_url]


def test_add_photos_preserves_existing_photos(
    api_container,
    photo_url,
    tmp_path,
):
    from PIL import Image

    second_path = tmp_path / "second.png"

    Image.new("RGB", (128, 128)).save(second_path)

    second_url = second_path.as_uri()

    current = [photo_url]

    result = api_container.generation_api.add_photos(
        current_photos=current,
        new_sources=[second_url],
    )

    assert result == [
        photo_url,
        second_url,
    ]

    assert current == [photo_url]


def test_add_photos_does_not_duplicate_sources(
    api_container,
    photo_url,
):
    result = api_container.generation_api.add_photos(
        current_photos=[photo_url],
        new_sources=[
            photo_url,
            photo_url,
        ],
    )

    assert result == [photo_url]


def test_remove_photo(
    api_container,
    photo_url,
):
    result = api_container.generation_api.remove_photo(
        current_photos=[photo_url],
        target=photo_url,
    )

    assert result == []


def test_remove_unknown_photo(
    api_container,
    photo_url,
):
    result = api_container.generation_api.remove_photo(
        current_photos=[photo_url],
        target="file:///unknown.png",
    )

    assert result == [photo_url]


def test_crop_without_rectangle_preserves_source(
    api_container,
    photo_url,
):
    result = api_container.generation_api.crop_photo(
        target=photo_url,
        crop_rect=None,
    )

    assert result == photo_url


def test_crop_returns_photo_source(
    api_container,
    photo_url,
):
    crop_rect = CropRectDto(
        x=0.1,
        y=0.1,
        width=0.8,
        height=0.8,
    )

    result = api_container.generation_api.crop_photo(
        target=photo_url,
        crop_rect=crop_rect,
    )

    assert isinstance(result, str)
    assert result


def test_generation_returns_result_dto(
    api_container,
    generation_request,
):
    result = api_container.generation_api.start_generation(
        generation_request,
    )

    assert isinstance(
        result,
        GenerationResultDto,
    )


def test_generation_returns_terminal_status(
    api_container,
    generation_request,
):
    result = api_container.generation_api.start_generation(
        generation_request,
    )

    assert result.status in {
        JobStatus.DONE,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    }


def test_successful_generation_creates_history_record(
    api_container,
    generation_request,
):
    result = api_container.generation_api.start_generation(
        generation_request,
    )

    assert result.status == JobStatus.DONE
    assert result.record_id is not None

    record = api_container.history_api.get_record(
        result.record_id,
    )

    assert record is not None
    assert record.id == result.record_id
    assert record.status == JobStatus.DONE


def test_generation_result_matches_history(
    api_container,
    generation_request,
):
    result = api_container.generation_api.start_generation(
        generation_request,
    )

    assert result.status == JobStatus.DONE
    assert result.record_id is not None

    record = api_container.history_api.get_record(
        result.record_id,
    )

    assert record is not None

    assert record.status == result.status
    assert record.preview_url == result.preview_url
    assert record.model_path == result.model_path
    assert record.info_text == result.info_text


def test_generation_respects_pre_cancelled_event(
    api_container,
    generation_request,
):
    cancel = Event()
    cancel.set()

    result = api_container.generation_api.start_generation(
        generation_request,
        cancel=cancel,
    )

    assert result.status == JobStatus.CANCELLED
    assert result.record_id is None


def test_cancelled_generation_does_not_create_history(
    api_container,
    generation_request,
):
    before = {
        record.id
        for record in api_container.history_api.list_records()
    }

    cancel = Event()
    cancel.set()

    result = api_container.generation_api.start_generation(
        generation_request,
        cancel=cancel,
    )

    after = {
        record.id
        for record in api_container.history_api.list_records()
    }

    assert result.status == JobStatus.CANCELLED
    assert before == after


def test_generation_does_not_clear_cancel_event(
    api_container,
    generation_request,
):
    cancel = Event()
    cancel.set()

    api_container.generation_api.start_generation(
        generation_request,
        cancel=cancel,
    )

    assert cancel.is_set()


def test_generation_after_cancellation(
    api_container,
    generation_request,
):
    first_cancel = Event()
    first_cancel.set()

    first = api_container.generation_api.start_generation(
        generation_request,
        cancel=first_cancel,
    )

    second_cancel = Event()

    second = api_container.generation_api.start_generation(
        generation_request,
        cancel=second_cancel,
    )

    assert first.status == JobStatus.CANCELLED
    assert second.status == JobStatus.DONE

    assert first_cancel.is_set()
    assert not second_cancel.is_set()


def test_generation_creates_unique_record_ids(
    api_container,
    generation_request,
):
    first = api_container.generation_api.start_generation(
        generation_request,
    )

    second = api_container.generation_api.start_generation(
        generation_request,
    )

    assert first.status == JobStatus.DONE
    assert second.status == JobStatus.DONE

    assert first.record_id is not None
    assert second.record_id is not None

    assert first.record_id != second.record_id