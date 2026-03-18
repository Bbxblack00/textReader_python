import logging
from pathlib import Path

import pygame

from piper_reader.utils import log_call

logger = logging.getLogger(__name__)


class AudioPlayer:

    def __init__(self) -> None:
        try:
            pygame.mixer.init()
        except pygame.error as exc:
            raise RuntimeError(f"Errore inizializzazione audio: {exc}") from exc

    @log_call
    def play(self, file_path: str) -> None:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File audio non trovato: {path}")
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.play()

    @log_call
    def pause(self) -> None:
        pygame.mixer.music.pause()

    @log_call
    def resume(self) -> None:
        pygame.mixer.music.unpause()

    @log_call
    def stop(self) -> None:
        pygame.mixer.music.stop()

    def is_playing(self) -> bool:
        return bool(pygame.mixer.music.get_busy())
