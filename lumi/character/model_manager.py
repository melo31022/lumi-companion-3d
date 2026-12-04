from __future__ import annotations

import re
import shutil
import uuid
from pathlib import Path

from lumi.config import get_data_dir


SUPPORTED_MODEL_EXTENSIONS = {".vrm", ".glb", ".gltf", ".fbx", ".obj", ".stl"}
BUNDLE_EXTENSIONS = {".gltf", ".fbx", ".obj"}
MAX_IMPORT_BYTES = 512 * 1024 * 1024
IGNORED_NAMES = {"__pycache__", ".git", "node_modules", ".DS_Store", "Thumbs.db"}


class ModelImportError(ValueError):
    """Raised when a 3D model cannot be safely imported."""


def _folder_size(folder: Path) -> int:
    total = 0
    for item in folder.rglob("*"):
        relative_parts = item.relative_to(folder).parts
        if (
            item.is_symlink()
            or any(part in IGNORED_NAMES for part in relative_parts)
            or not item.is_file()
        ):
            continue
        try:
            total += item.stat().st_size
        except OSError as exc:
            raise ModelImportError(f"Não consegui ler o arquivo auxiliar: {item.name}") from exc
        if total > MAX_IMPORT_BYTES:
            return total
    return total


def _safe_name(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._")
    return cleaned[:48] or "modelo-3d"


def _copy_bundle(source_folder: Path, destination: Path) -> None:
    def ignore(directory: str, names: list[str]) -> set[str]:
        ignored = set()
        for name in names:
            item = Path(directory) / name
            if name in IGNORED_NAMES or item.is_symlink():
                ignored.add(name)
        return ignored

    shutil.copytree(source_folder, destination, ignore=ignore)


def import_model(source: Path | str, data_dir: Path | None = None) -> Path:
    """Copy a supported 3D model into Lumi's managed user-data directory.

    glTF, FBX and OBJ are imported with their containing folder so relative
    textures, buffers and material files keep the same relative paths.
    """
    source_path = Path(source).expanduser()
    if not source_path.is_file():
        raise ModelImportError("Selecione um arquivo de modelo 3D válido.")

    extension = source_path.suffix.lower()
    if extension not in SUPPORTED_MODEL_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_MODEL_EXTENSIONS))
        raise ModelImportError(f"Formato não suportado. Formatos aceitos: {supported}")

    try:
        source_path = source_path.resolve(strict=True)
        required_size = (
            _folder_size(source_path.parent)
            if extension in BUNDLE_EXTENSIONS
            else source_path.stat().st_size
        )
    except OSError as exc:
        raise ModelImportError("Não consegui acessar o modelo selecionado.") from exc

    if required_size <= 0:
        raise ModelImportError("O arquivo ou pasta do modelo está vazio.")
    if required_size > MAX_IMPORT_BYTES:
        raise ModelImportError("O modelo e seus arquivos auxiliares ultrapassam o limite de 512 MB.")

    root = Path(data_dir) if data_dir else get_data_dir()
    models_dir = root / "models"
    models_dir.mkdir(parents=True, exist_ok=True)

    folder_name = f"{_safe_name(source_path.stem)}-{uuid.uuid4().hex[:8]}"
    destination_folder = models_dir / folder_name
    destination_folder.mkdir(parents=True, exist_ok=False)

    try:
        if extension in BUNDLE_EXTENSIONS:
            # Preserve sibling textures/materials and relative paths for these formats.
            shutil.rmtree(destination_folder)
            _copy_bundle(source_path.parent, destination_folder)
            destination_file = destination_folder / source_path.name
            if not destination_file.is_file():
                raise ModelImportError("O arquivo principal não foi copiado.")
        else:
            destination_file = destination_folder / source_path.name
            shutil.copy2(source_path, destination_file)
        return destination_file
    except Exception as exc:
        shutil.rmtree(destination_folder, ignore_errors=True)
        if isinstance(exc, ModelImportError):
            raise
        raise ModelImportError(f"Não consegui importar o modelo: {exc}") from exc
