from lumi.voice.providers import _audio_target


def test_audio_cache_keeps_only_four_previous_files(monkeypatch, tmp_path):
    monkeypatch.setattr("lumi.voice.providers.get_data_dir", lambda: tmp_path)
    cache_dir = tmp_path / "audio-cache"
    cache_dir.mkdir()

    for index in range(8):
        (cache_dir / f"lumi-old-{index}.mp3").write_bytes(b"temporary")

    target = _audio_target()

    assert target.parent == cache_dir
    assert len(list(cache_dir.glob("lumi-*.mp3"))) == 4
    assert not target.exists()


def test_audio_cache_supports_wav(monkeypatch, tmp_path):
    monkeypatch.setattr("lumi.voice.providers.get_data_dir", lambda: tmp_path)
    target = _audio_target(".wav")
    assert target.suffix == ".wav"
    assert target.parent.name == "audio-cache"
