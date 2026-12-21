from __future__ import annotations

import logging
import os
import threading
from collections.abc import Sequence
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import monotonic
from typing import Protocol
from urllib.parse import unquote, urlsplit

from PIL import Image, ImageOps

from face3d.application.dto.generation_dto import (
    CropRectDto,
    GenerationParameterDto,
    GenerationRequestDto,
    GenerationResultDto,
)
from face3d.application.dto.history_dto import HistoryRecordDto
from face3d.domain.contracts import (
    FaceMeshReconstructorInterface,
    FaceReconstructionInterface,
)
from face3d.domain.enums import JobStatus
from face3d.domain.errors import CancelledError, Face3DError
from face3d.domain.models import ReconstructionConfig
from face3d.application.dto.settings_dto import SettingValue


_logger = logging.getLogger(__name__)


class _RecordStorage(Protocol):
    def next_id(self) -> str: ...

    def add(self, record: HistoryRecordDto) -> None: ...


class LocalGenerationApi:
    """Runs the local model pipeline and records each terminal result."""

    def __init__(
        self,
        backend: FaceReconstructionInterface,
        mesh_reconstructor: FaceMeshReconstructorInterface,
        storage: _RecordStorage,
        output_dir: str | Path,
    ) -> None:
        self._backend = backend
        self._mesh_reconstructor = mesh_reconstructor
        self._storage = storage
        self._output_dir = Path(output_dir)
        # История живёт до закрытия приложения и ссылается на эти же снимки.
        self._crop_dir: TemporaryDirectory | None = None
        self._crop_sources: dict[str, Path] = {}

    def add_photos(
        self,
        current_photos: list[str],
        new_sources: list[str],
    ) -> list[str]:
        result = list(current_photos)
        # Вернуть оригинал можно, только убрав его обрезанную копию из списка.
        cropped_sources = {
            self._crop_sources[url]
            for url in current_photos
            if url in self._crop_sources
        }
        for source in new_sources:
            if not source or source in result:
                continue
            if cropped_sources and _photo_path(source).resolve() in cropped_sources:
                continue
            result.append(source)
        return result

    def remove_photo(
        self,
        current_photos: list[str],
        target: str,
    ) -> list[str]:
        return [photo for photo in current_photos if photo != target]

    def crop_photo(
        self,
        target: str,
        crop_rect: CropRectDto | None = None,
    ) -> str:
        if crop_rect is None:
            return target

        try:
            source = _photo_path(target)
            with Image.open(source) as opened:
                # Соответствует autoTransform в окне просмотра.
                image = ImageOps.exif_transpose(opened)
                width, height = image.size
                # Округляем размер один раз, чтобы квадрат не потерял пиксель.
                w = min(width, round(crop_rect.width * width))
                h = min(height, round(crop_rect.height * height))
                if w < 1 or h < 1:
                    raise ValueError("Выберите область большего размера.")
                left = min(width - w, round(crop_rect.x * width))
                top = min(height - h, round(crop_rect.y * height))
                box = (left, top, left + w, top + h)
                cropped = image.crop(box).convert("RGB")
                cropped.info.clear()

            if self._crop_dir is None:
                self._crop_dir = TemporaryDirectory(prefix="face3d-crops-")

            with NamedTemporaryFile(
                dir=self._crop_dir.name, suffix=".png", delete=False
            ) as output:
                cropped.save(output, format="PNG", compress_level=1)

            url = Path(output.name).resolve().as_uri()
            self._crop_sources[url] = self._crop_sources.get(target, source.resolve())
            return url
        except (OSError, Image.DecompressionBombError) as exc:
            raise ValueError(
                "Не удалось обрезать фотографию. Проверьте файл и место на диске."
            ) from exc

    def start_generation(
        self,
        request: GenerationRequestDto,
        *,
        cancel: threading.Event | None = None,
    ) -> GenerationResultDto:
        started = monotonic()
        created_at = datetime.now(timezone.utc)
        cancel_event = cancel if cancel is not None else threading.Event()
        if cancel_event.is_set():
            return self._cancelled_result()

        record_id = self._storage.next_id()
        if len(request.photo_urls) != 1:
            message = (
                "Для локальной реконструкции требуется ровно одна фотография."
            )
            return self._save_failed(
                record_id,
                created_at,
                started,
                message,
                "INVALID_PHOTO_COUNT",
            )

        obj_path: Path | None = None
        ply_path: Path | None = None
        try:
            photo_path = _photo_path(request.photo_urls[0])
            if cancel_event.is_set():
                return self._cancelled_result()

            config = _reconstruction_config(request.parameters)
            reconstruction = self._backend.reconstruct(
                photo_path,
                config,
                cancel=cancel_event,
            )
            if cancel_event.is_set():
                return self._cancelled_result()

            self._output_dir.mkdir(parents=True, exist_ok=True)
            base_name = self._crop_sources.get(request.photo_urls[0], photo_path).stem
            obj_path = self._output_dir / f"{base_name}_{record_id}_face.obj"
            ply_path = self._output_dir / f"{base_name}_{record_id}_face.ply"
            self._mesh_reconstructor.export_mesh(
                reconstruction.mesh,
                obj_path,
            )
            self._mesh_reconstructor.export_mesh(
                reconstruction.mesh,
                ply_path,
            )
            if cancel_event.is_set():
                _remove_outputs(obj_path, ply_path)
                return self._cancelled_result()

        except CancelledError:
            return self._cancelled_result()
        except (
            Face3DError,
            OSError,
            RuntimeError,
            ValueError,
        ) as exc:
            _remove_outputs_if_present(
                obj_path,
                ply_path,
            )
            _logger.exception("Local face reconstruction failed.")
            return self._save_failed(
                record_id,
                created_at,
                started,
                str(exc) or type(exc).__name__,
                "GENERATION_FAILED",
            )

        result = GenerationResultDto(
            status=JobStatus.DONE,
            record_id=record_id,
            info_text="Реконструкция завершена. Созданы модели OBJ и PLY.",
            preview_url=request.photo_urls[0],
            model_path=str(obj_path),
        )
        self._storage.add(
            HistoryRecordDto(
                id=record_id,
                created_at=created_at,
                status=result.status,
                duration_seconds=monotonic() - started,
                preview_url=result.preview_url,
                model_path=result.model_path,
                info_text=result.info_text,
            )
        )
        return result

    def _save_failed(
        self,
        record_id: str,
        created_at: datetime,
        started: float,
        message: str,
        error_code: str,
    ) -> GenerationResultDto:
        result = GenerationResultDto(
            status=JobStatus.FAILED,
            record_id=record_id,
            info_text=message,
            error_code=error_code,
        )
        self._storage.add(
            HistoryRecordDto(
                id=record_id,
                created_at=created_at,
                status=result.status,
                duration_seconds=monotonic() - started,
                info_text=result.info_text,
            )
        )
        return result

    @staticmethod
    def _cancelled_result() -> GenerationResultDto:
        return GenerationResultDto(
            status=JobStatus.CANCELLED,
            info_text="Реконструкция отменена.",
        )


def _photo_path(source: str) -> Path:
    parsed = urlsplit(source)
    if parsed.scheme.lower() == "file":
        decoded_path = unquote(parsed.path)
        if os.name == "nt" and len(decoded_path) > 2:
            if decoded_path[0] == "/" and decoded_path[2] == ":":
                decoded_path = decoded_path[1:]
        if parsed.netloc:
            decoded_path = f"//{parsed.netloc}{decoded_path}"
        path = Path(decoded_path)
    elif not parsed.scheme or (
        len(parsed.scheme) == 1 and len(source) > 2 and source[1] == ":"
    ):
        path = Path(source)
    else:
        raise ValueError("Only local photo files can be reconstructed.")

    if not path.is_file():
        raise FileNotFoundError(f"Photo not found: {path}")
    return path


def _reconstruction_config(
    parameters: Sequence[GenerationParameterDto],
) -> ReconstructionConfig:
    values: dict[str, SettingValue] = {}
    for parameter in parameters:
        if parameter.key in values:
            raise ValueError(
                f"Duplicate reconstruction parameter: {parameter.key}"
            )
        values[parameter.key] = parameter.value

    defaults = ReconstructionConfig()

    def number(key: str, default: float) -> float:
        value = values.get(key, default)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Reconstruction parameter {key} must be numeric.")
        numeric_value = float(value)
        if not isfinite(numeric_value):
            raise ValueError(f"Reconstruction parameter {key} must be finite.")
        return numeric_value

    def optional_number(
        key: str,
        default: float | None,
    ) -> float | None:
        if key not in values:
            return default
        return number(key, 0.0)

    focal_length = number("focal_length_px", 0.0)
    if focal_length is not None and focal_length < 0:
        raise ValueError("focal_length_px must be >= 0.")

    mesh_stride = number("mesh_stride", float(defaults.mesh_stride))
    min_face_pixels = number(
        "min_face_pixels",
        float(defaults.min_face_pixels),
    )
    return ReconstructionConfig(
        mesh_stride=int(round(mesh_stride)),
        max_depth_jump=optional_number(
            "max_depth_jump",
            defaults.max_depth_jump,
        ),
        focal_length_px=(
            focal_length
            if focal_length > 0
            else None
        ),
        hfov_deg=number("hfov_deg", defaults.hfov_deg),
        depth_range=number("depth_range", defaults.depth_range),
        min_face_pixels=int(round(min_face_pixels)),
        brightness=number("brightness", defaults.brightness),
        contrast=number("contrast", defaults.contrast),
        gamma=number("gamma", defaults.gamma),
    )


def _remove_outputs(
    *paths: Path,
) -> None:
    for path in paths:
        path.unlink(missing_ok=True)


def _remove_outputs_if_present(
    *paths: Path | None,
) -> None:
    for path in paths:
        if path is None:
            continue
        try:
            path.unlink(missing_ok=True)
        except OSError:
            _logger.warning("Could not remove incomplete model file %s.", path)