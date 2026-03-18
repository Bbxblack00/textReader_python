import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from piper_reader.tts import TTSEngine


@pytest.fixture()
def engine(tmp_path):
    fake_model = tmp_path / "model.onnx"
    fake_model.write_bytes(b"\x00" * 16)
    return TTSEngine(str(fake_model))


def test_load_model_ok(engine):
    engine.load_model()
    assert engine._ready is True


def test_load_model_missing_file(tmp_path):
    eng = TTSEngine(str(tmp_path / "nonexistent.onnx"))
    with pytest.raises(FileNotFoundError, match="Modello non trovato"):
        eng.load_model()


def test_synthesize_before_load_raises(engine):
    with pytest.raises(RuntimeError, match="non caricato"):
        engine.synthesize_to_wav("ciao", "out.wav")


def test_synthesize_calls_piper_cli(engine, tmp_path):
    engine._ready = True
    out = tmp_path / "out.wav"
    out.write_bytes(b"\x00" * 100)

    mock_result = MagicMock()
    mock_result.returncode = 0

    with patch("piper_reader.tts.subprocess.run", return_value=mock_result) as mock_run:
        engine.synthesize_to_wav("testo di prova", str(out))
        args = mock_run.call_args[0][0]
        assert "piper" in args
        assert "--model" in args
        assert "--output_file" in args


def test_synthesize_raises_on_cli_error(engine, tmp_path):
    engine._ready = True
    out = tmp_path / "out.wav"

    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stderr = "errore piper"

    with patch("piper_reader.tts.subprocess.run", return_value=mock_result):
        with pytest.raises(RuntimeError, match="Piper CLI error"):
            engine.synthesize_to_wav("testo", str(out))


def test_synthesize_raises_on_empty_output(engine, tmp_path):
    engine._ready = True
    out = tmp_path / "out.wav"

    mock_result = MagicMock()
    mock_result.returncode = 0

    with patch("piper_reader.tts.subprocess.run", return_value=mock_result):
        with pytest.raises(RuntimeError, match="non valido"):
            engine.synthesize_to_wav("testo", str(out))