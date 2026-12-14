from __future__ import annotations

from hashlib import file_digest, sha256
from pathlib import Path
from typing import Annotated, Any

from pydantic import BaseModel, Field, RootModel, StringConstraints, model_validator

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = BACKEND_ROOT / "app" / "data" / "model_registry.json"
SHA256 = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]


class ModelManifest(BaseModel):
    version: str
    runtime: str
    stage: str
    artifact_path: str
    legacy_path: str | None = None
    entrypoint: str | None = None
    files: dict[str, SHA256] = Field(min_length=1)
    classes: list[str] = Field(min_length=1)
    preprocessing: dict[str, Any]
    thresholds: dict[str, Any]
    metrics: dict[str, Any]
    provenance: dict[str, Any]
    model_card: str

    @model_validator(mode="after")
    def validate_entrypoint(self) -> ModelManifest:
        if self.entrypoint is not None and set(self.files) != {self.entrypoint}:
            raise ValueError("Single-file artifact must declare exactly its entrypoint hash")
        return self

    def resolve(self, override: str | None) -> Path:
        path = (BACKEND_ROOT / (override or self.artifact_path)).resolve()
        if override is None and self.legacy_path and not path.exists():
            return (BACKEND_ROOT / self.legacy_path).resolve()
        return path

    def verify(self, path: Path) -> None:
        root = path if self.entrypoint is None else path.parent
        for relative_name, expected in self.files.items():
            target = path if relative_name == self.entrypoint else (root / relative_name).resolve()
            name = Path(relative_name)
            if not target.is_relative_to(root) or name.is_absolute() or ".." in name.parts:
                raise ValueError("Artifact file escapes its model directory")
            with target.open("rb") as stream:
                if file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError(f"Unexpected artifact SHA-256 for {relative_name}")

    def trace(self) -> dict[str, Any]:
        hashes = "\n".join(f"{name}:{digest}" for name, digest in sorted(self.files.items()))
        artifact_hash = self.files.get(self.entrypoint) if self.entrypoint else sha256(hashes.encode()).hexdigest()
        return {
            "version": self.version,
            "runtime": self.runtime,
            "stage": self.stage,
            "artifact_sha256": artifact_hash,
            "preprocessing": self.preprocessing,
            "thresholds": self.thresholds,
        }


def load_model_registry() -> dict[str, ModelManifest]:
    return RootModel[dict[str, ModelManifest]].model_validate_json(
        REGISTRY_PATH.read_text(encoding="utf-8")
    ).root
