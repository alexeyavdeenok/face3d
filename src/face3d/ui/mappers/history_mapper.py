from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from face3d.domain.enums import JobStatus

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
    HistoryFiltersDto,
    HistoryFilterOptionsDto,
    HistorySort,
)


ALL_STATUSES = "Все"
ALL_DATES = "Все даты"

DATE_FORMAT = "%d.%m.%Y"


STATUS_LABELS: dict[JobStatus, str] = {
    JobStatus.PENDING: "Ожидание",
    JobStatus.RUNNING: "Выполняется",
    JobStatus.DONE: "Выполнено",
    JobStatus.FAILED: "Ошибка",
    JobStatus.CANCELLED: "Отменено",
}


SORT_LABELS: dict[HistorySort, str] = {
    HistorySort.NEWEST: "Сначала новые",
    HistorySort.OLDEST: "Сначала старые",
    HistorySort.DURATION: "По длительности",
}


STATUS_BY_LABEL: dict[str, JobStatus] = {
    label: status
    for status, label in STATUS_LABELS.items()
}


SORT_BY_LABEL: dict[str, HistorySort] = {
    label: sort
    for sort, label in SORT_LABELS.items()
}


# ==========================================
# Записи истории
# ==========================================


def history_record_to_qml(
    record: HistoryRecordDto,
) -> dict[str, Any]:
    """Преобразует запись истории в формат QML."""

    return {
        "id": record.id,

        "date": record.created_at.astimezone().strftime(
            DATE_FORMAT
        ),

        "status": STATUS_LABELS[record.status],

        "duration": (
            f"{record.duration_seconds:.1f}"
            .rstrip("0")
            .rstrip(".")
            + "с"
        ),

        "imageUrl": record.preview_url or "",

        "model_path": record.model_path,

        "info_text": record.info_text,
    }


def history_records_to_qml(
    records: list[HistoryRecordDto],
) -> list[dict[str, Any]]:
    """Преобразует список записей истории."""

    return [
        history_record_to_qml(record)
        for record in records
    ]


# ==========================================
# Доступные фильтры
# ==========================================


def history_options_to_qml(
    options: HistoryFilterOptionsDto,
) -> dict[str, list[str]]:
    """Преобразует доступные фильтры в формат QML."""

    return {
        "status": [
            ALL_STATUSES,
            *[
                STATUS_LABELS[status]
                for status in options.statuses
            ],
        ],

        "date": [
            ALL_DATES,
            *[
                value.strftime(DATE_FORMAT)
                for value in options.dates
            ],
        ],

        "sort": [
            SORT_LABELS[sort]
            for sort in options.sorts
        ],
    }


# ==========================================
# Активные фильтры
# ==========================================


def history_filters_to_qml(
    filters: HistoryFiltersDto,
) -> dict[str, str]:
    """Преобразует активные фильтры в формат QML."""

    return {
        "status": (
            STATUS_LABELS[filters.status]
            if filters.status is not None
            else ALL_STATUSES
        ),

        "date": (
            filters.date.strftime(DATE_FORMAT)
            if filters.date is not None
            else ALL_DATES
        ),

        "sort": SORT_LABELS[filters.sort],
    }


def history_filters_from_qml(
    values: Mapping[str, Any],
) -> HistoryFiltersDto:
    """Преобразует значения фильтров QML в DTO."""

    status_label = values.get(
        "status",
        ALL_STATUSES,
    )

    date_label = values.get(
        "date",
        ALL_DATES,
    )

    sort_label = values.get(
        "sort",
        SORT_LABELS[HistorySort.NEWEST],
    )

    # ----------------------------------------
    # Статус
    # ----------------------------------------

    if status_label in (None, "", ALL_STATUSES):
        status = None

    else:
        status = STATUS_BY_LABEL.get(
            str(status_label)
        )

        if status is None:
            raise ValueError(
                f"Неизвестный статус: {status_label}"
            )

    # ----------------------------------------
    # Дата
    # ----------------------------------------

    if date_label in (None, "", ALL_DATES):
        selected_date = None

    else:
        try:
            selected_date = datetime.strptime(
                str(date_label),
                DATE_FORMAT,
            ).date()

        except ValueError as exc:
            raise ValueError(
                f"Некорректная дата: {date_label}"
            ) from exc

    # ----------------------------------------
    # Сортировка
    # ----------------------------------------

    sort = SORT_BY_LABEL.get(
        str(sort_label)
    )

    if sort is None:
        raise ValueError(
            f"Неизвестная сортировка: {sort_label}"
        )

    return HistoryFiltersDto(
        status=status,
        date=selected_date,
        sort=sort,
    )


# ==========================================
# Нормализация фильтров
# ==========================================


def normalize_history_filters(
    filters: HistoryFiltersDto,
    options: HistoryFilterOptionsDto,
) -> HistoryFiltersDto:
    """Сбрасывает фильтры, которые больше недоступны."""

    status = filters.status
    selected_date = filters.date
    sort = filters.sort

    if (
        status is not None
        and status not in options.statuses
    ):
        status = None

    if (
        selected_date is not None
        and selected_date not in options.dates
    ):
        selected_date = None

    if sort not in options.sorts:
        sort = (
            options.sorts[0]
            if options.sorts
            else HistorySort.NEWEST
        )

    return HistoryFiltersDto(
        status=status,
        date=selected_date,
        sort=sort,
    )