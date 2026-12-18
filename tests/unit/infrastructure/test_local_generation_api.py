from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from threading import Event

import numpy as np

from face3d.application.dto.generation_dto import (
    GenerationParameterDto,
    GenerationRequestDto,
)
from face3d.application.dto.history_dto import HistoryRecordDto
from face3d.domain.contracts import (
    FaceDepthModelInterface,
    FaceMeshReconstructorInterface,
    FaceReconstructionInterface,
)
from face3d.domain.enums import DepthMode, JobStatus
from face3d.domain.errors import InvalidInputError
from face3d.domain.models import (
    DepthMap,
    FaceMesh,
    ImageInput,
    ModelInfo,
    ProgressFn,
    ReconstructionConfig,
    ReconstructionResult,
)
from face3d.infrastructure.export.local_export_api import LocalExportApi
from face3d.infrastructure.inference.local_backend import LocalFaceReconstruction
from face3d.infrastructure.inference.local_generation_api import LocalGenerationApi
from face3d.infrastructure.inference.mediapipe_mesh_reconstructor import (
    MediaPipeFaceMeshReconstructor,
)
from face3d.infrastructure.inference.onnx_depth_model import OnnxFaceDepthModel
from face3d.ui.mocks.record_storage import MockRecordStorage


class FakeBackend(FaceReconstructionInterface):
    def __init__(self) -> None:
        self.reconstruction_calls = 0
        self.last_config: ReconstructionConfig | None = None

    def load_weights(self, path: str | Path) -> None:
        return None

    def reconstruct(
        self,
        image: ImageInput,
        config: ReconstructionConfig | None = None,
        *,
        progress: ProgressFn | None = None,
        cancel: Event | None = None,
    ) -> ReconstructionResult:
        self.reconstruction_calls += 1
        self.last_config = config
        if cancel is not None and cancel.is_set():
            raise RuntimeError("cancelled")
        mesh = FaceMesh(
            vertices=np.zeros((3, 3), dtype=np.float32),
            faces=np.array([[0, 1, 2]], dtype=np.int32),
        )
        return ReconstructionResult(
            depth_map=DepthMap(
                values=np.zeros((2, 2), dtype=np.float32),
                mode=DepthMode.RELATIVE,
                width=2,
                height=2,
            ),
            mesh=mesh,
            total_time_ms=0.0,
            model_info=self.get_info(),
            source_name=Path(image).name if isinstance(image, (str, Path)) else None,
        )

    def is_ready(self) -> bool:
        return True

    def unload(self) -> None:
        return None

    def get_info(self) -> ModelInfo:
        return ModelInfo(
            name="Fake",
            version="1",
            backend="test",
            device="cpu",
        )


class FakeMeshReconstructor(FaceMeshReconstructorInterface):
    def reconstruct(
        self,
        image: ImageInput,
        depth_map: DepthMap,
        config: ReconstructionConfig,
        *,
        cancel: Event | None = None,
    ) -> FaceMesh:
        return FaceMesh(
            vertices=np.zeros((3, 3), dtype=np.float32),
            faces=np.array([[0, 1, 2]], dtype=np.int32),
        )

    def export_mesh(
        self,
        mesh: FaceMesh,
        path: str | Path,
    ) -> Path:
        target = Path(path)
        target.write_text("mesh", encoding="utf-8")
        return target


def test_local_adapters_implement_domain_inference_interfaces(tmp_path):
    depth_model = OnnxFaceDepthModel(tmp_path / "depth.onnx")
    mesh_reconstructor = MediaPipeFaceMeshReconstructor(
        tmp_path / "landmarker.task"
    )
    backend = LocalFaceReconstruction(
        depth_model=depth_model,
        mesh_reconstructor=mesh_reconstructor,
    )

    assert isinstance(depth_model, FaceDepthModelInterface)
    assert isinstance(mesh_reconstructor, FaceMeshReconstructorInterface)
    assert isinstance(backend, FaceReconstructionInterface)


def test_local_generation_creates_obj_and_ply_and_records_result(
    tmp_path,
):
    photo = tmp_path / "portrait.jpg"
    photo.write_bytes(b"test image placeholder")
    backend = FakeBackend()
    storage = MockRecordStorage()
    api = LocalGenerationApi(
        backend=backend,
        mesh_reconstructor=FakeMeshReconstructor(),
        storage=storage,
        output_dir=tmp_path / "output",
    )

    result = api.start_generation(
        GenerationRequestDto(
            photo_urls=(photo.as_uri(),),
            parameters=(),
        )
    )

    assert result.status == JobStatus.DONE
    assert result.model_path is not None
    obj_path = Path(result.model_path)
    ply_path = obj_path.with_suffix(".ply")
    assert obj_path.is_file()
    assert ply_path.is_file()
    assert backend.reconstruction_calls == 1

    assert result.record_id is not None
    record = storage.get(result.record_id)
    assert record is not None
    assert record.model_path == result.model_path


def test_local_generation_requires_exactly_one_photo(tmp_path):
    backend = FakeBackend()
    storage = MockRecordStorage()
    api = LocalGenerationApi(
        backend=backend,
        mesh_reconstructor=FakeMeshReconstructor(),
        storage=storage,
        output_dir=tmp_path / "output",
    )

    result = api.start_generation(
        GenerationRequestDto(
            photo_urls=("file:///first.jpg", "file:///second.jpg"),
            parameters=(),
        )
    )

    assert result.status == JobStatus.FAILED
    assert result.error_code == "INVALID_PHOTO_COUNT"
    assert backend.reconstruction_calls == 0
    assert result.record_id is not None
    assert storage.get(result.record_id) is not None


def test_local_generation_uses_ui_values_for_mesh_configuration(tmp_path):
    photo = tmp_path / "portrait.jpg"
    photo.write_bytes(b"test image placeholder")
    backend = FakeBackend()
    api = LocalGenerationApi(
        backend=backend,
        mesh_reconstructor=FakeMeshReconstructor(),
        storage=MockRecordStorage(),
        output_dir=tmp_path / "output",
    )
    parameters = tuple(
        GenerationParameterDto(key=key, value=value)
        for key, value in (
            ("mesh_stride", 3.0),
            ("max_depth_jump", 0.15),
            ("focal_length_px", 420.0),
            ("hfov_deg", 90.0),
            ("depth_range", 0.8),
            ("min_face_pixels", 250.0),
            ("brightness", 0.7),
            ("contrast", 1.5),
            ("gamma", 1.2),
        )
    )

    result = api.start_generation(
        GenerationRequestDto(
            photo_urls=(photo.as_uri(),),
            parameters=parameters,
        )
    )

    assert result.status == JobStatus.DONE
    assert backend.last_config == ReconstructionConfig(
        mesh_stride=3,
        max_depth_jump=0.15,
        focal_length_px=420.0,
        hfov_deg=90.0,
        depth_range=0.8,
        min_face_pixels=250,
        brightness=0.7,
        contrast=1.5,
        gamma=1.2,
    )


def test_local_generation_surfaces_and_records_face_detection_failure(
    tmp_path,
):
    class NoFaceBackend(FakeBackend):
        def reconstruct(
            self,
            image: ImageInput,
            config: ReconstructionConfig | None = None,
            *,
            progress: ProgressFn | None = None,
            cancel: Event | None = None,
        ) -> ReconstructionResult:
            raise InvalidInputError("MediaPipe did not detect a face.")

    storage = MockRecordStorage()
    api = LocalGenerationApi(
        backend=NoFaceBackend(),
        mesh_reconstructor=FakeMeshReconstructor(),
        storage=storage,
        output_dir=tmp_path / "output",
    )
    photo = tmp_path / "portrait.jpg"
    photo.write_bytes(b"test image placeholder")

    result = api.start_generation(
        GenerationRequestDto(
            photo_urls=(photo.as_uri(),),
            parameters=(),
        )
    )

    assert result.status == JobStatus.FAILED
    assert result.info_text == "MediaPipe did not detect a face."
    assert result.record_id is not None
    record = storage.get(result.record_id)
    assert record is not None
    assert record.status == JobStatus.FAILED


def test_cancelled_local_generation_does_not_create_history(tmp_path):
    storage = MockRecordStorage()
    api = LocalGenerationApi(
        backend=FakeBackend(),
        mesh_reconstructor=FakeMeshReconstructor(),
        storage=storage,
        output_dir=tmp_path / "output",
    )
    cancel = Event()
    cancel.set()

    result = api.start_generation(
        GenerationRequestDto(
            photo_urls=("file:///portrait.jpg",),
            parameters=(),
        ),
        cancel=cancel,
    )

    assert result.status == JobStatus.CANCELLED
    assert storage.list_all() == []
    assert cancel.is_set()


def test_local_export_copies_generated_obj(tmp_path):
    source = tmp_path / "model.obj"
    source.write_text("generated mesh", encoding="utf-8")
    record = HistoryRecordDto(
        id="job-1",
        created_at=datetime.now(timezone.utc),
        status=JobStatus.DONE,
        duration_seconds=1.0,
        model_path=str(source),
    )
    target = tmp_path / "exported.obj"

    result = LocalExportApi().export_record(record, target.as_uri())

    assert result.status.value == "ok"
    assert result.path == str(target)
    assert target.read_text(encoding="utf-8") == "generated mesh"


def test_local_export_copies_selected_ply_variant(tmp_path):
    source = tmp_path / "model.obj"
    source.write_text("obj mesh", encoding="utf-8")
    source.with_suffix(".ply").write_text(
        "ply mesh",
        encoding="utf-8",
    )
    record = HistoryRecordDto(
        id="job-2",
        created_at=datetime.now(timezone.utc),
        status=JobStatus.DONE,
        duration_seconds=1.0,
        model_path=str(source),
    )
    target = tmp_path / "exported.ply"

    result = LocalExportApi().export_record(record, target.as_uri())

    assert result.status.value == "ok"
    assert result.path == str(target)
    assert target.read_text(encoding="utf-8") == "ply mesh"


def test_local_export_rejects_unsupported_format(tmp_path):
    source = tmp_path / "model.obj"
    source.write_text("generated mesh", encoding="utf-8")
    record = HistoryRecordDto(
        id="job-3",
        created_at=datetime.now(timezone.utc),
        status=JobStatus.DONE,
        duration_seconds=1.0,
        model_path=str(source),
    )

    result = LocalExportApi().export_record(
        record,
        str(tmp_path / "exported.stl"),
    )

    assert result.status.value == "error"
    assert result.error_code == "UNSUPPORTED_FORMAT"


def test_local_export_reports_missing_ply_variant(tmp_path):
    source = tmp_path / "model.obj"
    source.write_text("generated mesh", encoding="utf-8")
    record = HistoryRecordDto(
        id="job-4",
        created_at=datetime.now(timezone.utc),
        status=JobStatus.DONE,
        duration_seconds=1.0,
        model_path=str(source),
    )

    result = LocalExportApi().export_record(
        record,
        str(tmp_path / "exported.ply"),
    )

    assert result.status.value == "error"
    assert result.error_code == "MODEL_FILE_NOT_FOUND"
