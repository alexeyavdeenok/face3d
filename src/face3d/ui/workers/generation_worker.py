from __future__ import annotations

from threading import Event

from PySide6.QtCore import QObject, Signal, Slot

from face3d.application.api.generation_api import GenerationApi

from face3d.application.dto.generation_dto import (
    GenerationRequestDto,
    GenerationResultDto,
)

from face3d.domain.enums import JobStatus
from face3d.domain.errors import CancelledError


class GenerationWorker(QObject):
    """Выполняет реконструкцию в рабочем потоке Qt."""

    succeeded = Signal(object)
    failed = Signal(str)
    finished = Signal()

    def __init__(
        self,
        api: GenerationApi,
        request: GenerationRequestDto,
        cancel_event: Event,
    ) -> None:

        super().__init__()

        self._api = api
        self._request = request
        self._cancel_event = cancel_event

    @Slot()
    def run(self) -> None:
        try:
            if self._cancel_event.is_set():
                self.succeeded.emit(
                    self._cancelled_result()
                )
                return

            result = self._api.start_generation(
                self._request,
                cancel=self._cancel_event,
            )

            if not isinstance(result, GenerationResultDto):
                raise TypeError(
                    "Generation API returned an invalid result"
                )

            self.succeeded.emit(result)

        except CancelledError:
            self.succeeded.emit(
                self._cancelled_result()
            )

        except Exception as exc:
            self.failed.emit(
                str(exc) or type(exc).__name__
            )

        finally:
            self.finished.emit()

    @staticmethod
    def _cancelled_result() -> GenerationResultDto:
        return GenerationResultDto(
            status=JobStatus.CANCELLED,
            info_text="Реконструкция отменена.",
        )