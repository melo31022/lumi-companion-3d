from pathlib import Path

import pytest

from lumi.character.model_manager import (
    ModelImportError,
    SUPPORTED_MODEL_EXTENSIONS,
    import_model,
)


def test_import_glb_copies_model_into_lumi_data(tmp_path):
    source = tmp_path / "avatar.glb"
    source.write_bytes(b"glb model")
    data_dir = tmp_path / "app-data"

    imported = import_model(source, data_dir)

    assert imported.is_file()
    assert imported.name == "avatar.glb"
    assert imported.parent.parent == data_dir / "models"
    assert imported.read_bytes() == b"glb model"


def test_import_gltf_preserves_relative_textures_and_buffers(tmp_path):
    source_folder = tmp_path / "download"
    texture_folder = source_folder / "textures"
    texture_folder.mkdir(parents=True)
    source = source_folder / "avatar.gltf"
    source.write_text('{"asset":{"version":"2.0"}}', encoding="utf-8")
    (source_folder / "avatar.bin").write_bytes(b"mesh buffer")
    (texture_folder / "skin.png").write_bytes(b"texture")

    imported = import_model(source, tmp_path / "app-data")

    assert imported.is_file()
    assert (imported.parent / "avatar.bin").is_file()
    assert (imported.parent / "textures" / "skin.png").is_file()


def test_import_accepts_only_supported_model_extensions(tmp_path):
    source = tmp_path / "model.exe"
    source.write_bytes(b"not a model")

    with pytest.raises(ModelImportError, match="Formato não suportado"):
        import_model(source, tmp_path / "app-data")


def test_import_rejects_missing_file(tmp_path):
    with pytest.raises(ModelImportError, match="arquivo de modelo"):
        import_model(tmp_path / "missing.glb", tmp_path / "app-data")


def test_supported_formats_are_explicit():
    assert SUPPORTED_MODEL_EXTENSIONS == {".vrm", ".glb", ".gltf", ".fbx", ".obj", ".stl"}



def test_import_gltf_ignores_dependency_and_cache_folders(tmp_path, monkeypatch):
    from lumi.character import model_manager

    source_folder = tmp_path / "download"
    source_folder.mkdir()
    source = source_folder / "avatar.gltf"
    source.write_text('{"asset":{"version":"2.0"}}', encoding="utf-8")
    (source_folder / "avatar.bin").write_bytes(b"mesh")
    ignored = source_folder / "node_modules"
    ignored.mkdir()
    (ignored / "large-file.bin").write_bytes(b"x" * 256)

    monkeypatch.setattr(model_manager, "MAX_IMPORT_BYTES", 64)
    imported = model_manager.import_model(source, tmp_path / "app-data")

    assert imported.is_file()
    assert (imported.parent / "avatar.bin").is_file()
    assert not (imported.parent / "node_modules").exists()
