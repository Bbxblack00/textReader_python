from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

with patch("pygame.mixer.init"):
    from piper_reader.player import AudioPlayer


@pytest.fixture()
def player():
    with patch("pygame.mixer.init"):
        return AudioPlayer()


def test_play_missing_file_raises(player, tmp_path):
    with pytest.raises(FileNotFoundError):
        player.play(str(tmp_path / "ghost.wav"))


def test_play_calls_pygame(player, tmp_path):
    wav = tmp_path / "audio.wav"
    wav.write_bytes(b"\x00" * 50)
    with patch("pygame.mixer.music") as mock_music:
        player.play(str(wav))
        mock_music.load.assert_called_once_with(str(wav))
        mock_music.play.assert_called_once()


def test_pause_calls_pygame(player):
    with patch("pygame.mixer.music") as mock_music:
        player.pause()
        mock_music.pause.assert_called_once()


def test_resume_calls_pygame(player):
    with patch("pygame.mixer.music") as mock_music:
        player.resume()
        mock_music.unpause.assert_called_once()


def test_stop_calls_pygame(player):
    with patch("pygame.mixer.music") as mock_music:
        player.stop()
        mock_music.stop.assert_called_once()


def test_is_playing_true(player):
    with patch("pygame.mixer.music") as mock_music:
        mock_music.get_busy.return_value = True
        assert player.is_playing() is True


def test_is_playing_false(player):
    with patch("pygame.mixer.music") as mock_music:
        mock_music.get_busy.return_value = False
        assert player.is_playing() is False
