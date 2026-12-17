from __future__ import annotations

from face3d.application.api.history_api import HistoryApi

from face3d.application.dto.history_dto import (
    HistoryFilterOptionsDto,
    HistoryFiltersDto,
    HistoryRecordDto,
    HistorySort,
)

from face3d.domain.enums import JobStatus


def test_history_api_implements_protocol(
    api_container,
):
    assert isinstance(
        api_container.history_api,
        HistoryApi,
    )


def test_history_returns_list(
    api_container,
):
    records = api_container.history_api.list_records()

    assert isinstance(records, list)


def test_history_contains_record_dtos(
    api_container,
    completed_record,
):
    records = api_container.history_api.list_records()

    assert records

    assert all(
        isinstance(record, HistoryRecordDto)
        for record in records
    )


def test_get_existing_record(
    api_container,
    completed_record,
):
    result = api_container.history_api.get_record(
        completed_record.id,
    )

    assert result == completed_record


def test_get_unknown_record_returns_none(
    api_container,
):
    result = api_container.history_api.get_record(
        "__unknown_record__",
    )

    assert result is None


def test_history_record_has_valid_duration(
    completed_record,
):
    assert completed_record.duration_seconds >= 0


def test_history_record_has_timezone(
    completed_record,
):
    assert completed_record.created_at.tzinfo is not None

    assert (
        completed_record.created_at.utcoffset()
        is not None
    )


def test_filter_by_status(
    api_container,
    completed_record,
):
    records = api_container.history_api.list_records(
        HistoryFiltersDto(
            status=JobStatus.DONE,
        ),
    )

    assert completed_record in records

    assert all(
        record.status == JobStatus.DONE
        for record in records
    )


def test_filter_excludes_other_statuses(
    api_container,
    completed_record,
):
    records = api_container.history_api.list_records(
        HistoryFiltersDto(
            status=JobStatus.FAILED,
        ),
    )

    assert completed_record not in records

    assert all(
        record.status == JobStatus.FAILED
        for record in records
    )


def test_filter_by_date(
    api_container,
    completed_record,
):
    date = completed_record.created_at.astimezone().date()

    records = api_container.history_api.list_records(
        HistoryFiltersDto(
            date=date,
        ),
    )

    assert completed_record in records

    assert all(
        record.created_at.astimezone().date() == date
        for record in records
    )


def test_filter_by_status_and_date(
    api_container,
    completed_record,
):
    date = completed_record.created_at.astimezone().date()

    records = api_container.history_api.list_records(
        HistoryFiltersDto(
            status=JobStatus.DONE,
            date=date,
        ),
    )

    assert completed_record in records

    assert all(
        record.status == JobStatus.DONE
        and record.created_at.astimezone().date() == date
        for record in records
    )


def test_sort_newest(
    api_container,
    generation_request,
):
    for _ in range(3):
        result = api_container.generation_api.start_generation(
            generation_request,
        )

        assert result.status == JobStatus.DONE

    records = api_container.history_api.list_records(
        HistoryFiltersDto(
            sort=HistorySort.NEWEST,
        ),
    )

    dates = [
        record.created_at
        for record in records
    ]

    assert len(dates) >= 3

    assert dates == sorted(
        dates,
        reverse=True,
    )


def test_sort_oldest(
    api_container,
    generation_request,
):
    for _ in range(3):
        result = api_container.generation_api.start_generation(
            generation_request,
        )

        assert result.status == JobStatus.DONE

    records = api_container.history_api.list_records(
        HistoryFiltersDto(
            sort=HistorySort.OLDEST,
        ),
    )

    dates = [
        record.created_at
        for record in records
    ]

    assert len(dates) >= 3
    assert dates == sorted(dates)


def test_sort_duration(
    api_container,
    generation_request,
):
    for _ in range(3):
        result = api_container.generation_api.start_generation(
            generation_request,
        )

        assert result.status == JobStatus.DONE

    records = api_container.history_api.list_records(
        HistoryFiltersDto(
            sort=HistorySort.DURATION,
        ),
    )

    durations = [
        record.duration_seconds
        for record in records
    ]

    assert len(durations) >= 3
    assert durations == sorted(durations)


def test_filter_options_returns_dto(
    api_container,
):
    options = api_container.history_api.get_filter_options()

    assert isinstance(
        options,
        HistoryFilterOptionsDto,
    )


def test_filter_options_include_record_status(
    api_container,
    completed_record,
):
    options = api_container.history_api.get_filter_options()

    assert completed_record.status in options.statuses


def test_filter_options_include_record_date(
    api_container,
    completed_record,
):
    options = api_container.history_api.get_filter_options()

    date = completed_record.created_at.astimezone().date()

    assert date in options.dates


def test_filter_options_include_supported_sorts(
    api_container,
):
    options = api_container.history_api.get_filter_options()

    assert set(options.sorts) == {
        HistorySort.NEWEST,
        HistorySort.OLDEST,
        HistorySort.DURATION,
    }


def test_delete_existing_record(
    api_container,
    completed_record,
):
    deleted = api_container.history_api.delete_record(
        completed_record.id,
    )

    assert deleted is True

    assert api_container.history_api.get_record(
        completed_record.id,
    ) is None


def test_deleted_record_disappears_from_history(
    api_container,
    completed_record,
):
    api_container.history_api.delete_record(
        completed_record.id,
    )

    records = api_container.history_api.list_records()

    assert all(
        record.id != completed_record.id
        for record in records
    )


def test_delete_unknown_record_returns_false(
    api_container,
):
    result = api_container.history_api.delete_record(
        "__unknown_record__",
    )

    assert result is False


def test_repeated_delete_returns_false(
    api_container,
    completed_record,
):
    first = api_container.history_api.delete_record(
        completed_record.id,
    )

    second = api_container.history_api.delete_record(
        completed_record.id,
    )

    assert first is True
    assert second is False