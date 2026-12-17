from __future__ import annotations

from dataclasses import replace

import pytest

from face3d.application.api.export_api import ExportApi

from face3d.application.dto.export_dto import (
    ExportResultDto,
    ExportStatus,
)

from face3d.domain.enums import JobStatus


def test_export_api_implements_protocol(
    api_container,
):
    assert isinstance(
        api_container.export_api,
        ExportApi,
    )


def test_export_returns_result_dto(
    api_container,
    completed_record,
    tmp_path,
):
    target = tmp_path / "model.obj"

    result = api_container.export_api.export_record(
        completed_record,
        target_path=str(target),
    )

    assert isinstance(
        result,
        ExportResultDto,
    )


def test_export_completed_record(
    api_container,
    completed_record,
    tmp_path,
):
    target = tmp_path / "model.obj"

    result = api_container.export_api.export_record(
        completed_record,
        target_path=str(target),
    )

    assert result.status == ExportStatus.SUCCESS

    assert result.record_id == completed_record.id
    assert result.path is not None
    assert result.error_code is None


def test_export_preserves_target_path(
    api_container,
    completed_record,
    tmp_path,
):
    target = tmp_path / "face.obj"

    result = api_container.export_api.export_record(
        completed_record,
        target_path=str(target),
    )

    assert result.status == ExportStatus.SUCCESS
    assert result.path == str(target)


def test_export_without_explicit_target(
    api_container,
    completed_record,
):
    result = api_container.export_api.export_record(
        completed_record,
        target_path=None,
    )

    assert result.status == ExportStatus.SUCCESS
    assert result.path


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.PENDING,
        JobStatus.RUNNING,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    ],
)
def test_export_incomplete_record_returns_error(
    api_container,
    completed_record,
    tmp_path,
    status,
):
    record = replace(
        completed_record,
        status=status,
        model_path=None,
        preview_url=None,
    )

    target = tmp_path / "invalid.obj"

    result = api_container.export_api.export_record(
        record,
        target_path=str(target),
    )

    assert isinstance(
        result,
        ExportResultDto,
    )

    assert result.status == ExportStatus.ERROR

    assert result.record_id == record.id
    assert result.path is None
    assert result.error_code

    assert not target.exists()


def test_export_does_not_modify_history_record(
    api_container,
    completed_record,
    tmp_path,
):
    target = tmp_path / "model.obj"

    api_container.export_api.export_record(
        completed_record,
        target_path=str(target),
    )

    actual = api_container.history_api.get_record(
        completed_record.id,
    )

    assert actual == completed_record