from __future__ import annotations

import threading
from pathlib import Path
from time import perf_counter

from face3d.domain.contracts import (
    FaceDepthModelInterface,
    FaceMeshReconstructorInterface,
    FaceReconstructionInterface,
)
from face3d.domain.errors import CancelledError
from face3d.domain.models import (
    ImageInput,
    ModelInfo,
    ProgressFn,
    ReconstructionConfig,
    ReconstructionResult,
)


class LocalFaceReconstruction(FaceReconstructionInterface):
    """Orchestrates depth inference and depth-map mesh reconstruction."""

    def __init__(
        self,
        depth_model: FaceDepthModelInterface,
        mesh_reconstructor: FaceMeshReconstructorInterface,
    ) -> None:
        self._depth_model = depth_model
        self._mesh_reconstructor = mesh_reconstructor

    def load_weights(self, path: str | Path) -> None:
        self._depth_model.load_weights(path)

    def reconstruct(
        self,
        image: ImageInput,
        config: ReconstructionConfig | None = None,
        *,
        progress: ProgressFn | None = None,
        cancel: threading.Event | None = None,
    ) -> ReconstructionResult:
        started = perf_counter()
        _check_cancelled(cancel)
        if progress:
            progress(5, "Построение карты глубины")
        depth_map = self._depth_model.predict_depth(
            image,
            cancel=cancel,
        )

        _check_cancelled(cancel)
        if progress:
            progress(55, "Построение 3D-сетки")
        mesh = self._mesh_reconstructor.reconstruct(
            image,
            depth_map,
            config or ReconstructionConfig(),
            cancel=cancel,
        )
        _check_cancelled(cancel)
        if progress:
            progress(100, "Реконструкция завершена")

        source_name = (
            Path(image).name
            if isinstance(image, (str, Path))
            else None
        )
        return ReconstructionResult(
            depth_map=depth_map,
            mesh=mesh,
            total_time_ms=(perf_counter() - started) * 1000,
            model_info=self.get_info(),
            source_name=source_name,
        )

    def is_ready(self) -> bool:
        return self._depth_model.is_ready()

    def unload(self) -> None:
        self._depth_model.unload()

    def get_info(self) -> ModelInfo:
        return self._depth_model.get_info()


def _check_cancelled(cancel: threading.Event | None) -> None:
    if cancel is not None and cancel.is_set():
        raise CancelledError("Reconstruction was cancelled.")
