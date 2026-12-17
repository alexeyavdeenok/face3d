from __future__ import annotations

from dataclasses import replace

import pytest

from face3d.application.api.preview_api import PreviewApi

from face3d.domain.enums import JobStatus


def test_preview_api_implements_protocol(
    api_container,
):
    assert isinstance(
        api_container.preview_api,
        PreviewApi,
    )


def test_open_photo_preview(
    api_container,
    photo_url,
):
    result = api_container.preview_api.open_photo_preview(
        photo_url,
    )

    assert result is None


def test_open_completed_record_preview(
    api_container,
    completed_record,
):
    result = api_container.preview_api.open_record_preview(
        completed_record,
    )

    assert result is None


def test_empty_photo_preview_is_rejected(
    api_container,
):
    with pytest.raises(ValueError):
        api_container.preview_api.open_photo_preview(
            "",
        )


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.PENDING,
        JobStatus.RUNNING,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    ],
)
def test_incomplete_record_preview_is_rejected(
    api_container,
    completed_record,
    status,
):
    record = replace(
        completed_record,
        status=status,
        preview_url=None,
        model_path=None,
    )

    with pytest.raises(ValueError):
        api_container.preview_api.open_record_preview(
            record,
        )