import logging
import subprocess
from pathlib import Path

from piper_reader.utils import log_call

logger = logging.getLogger(__name__)


class TTSEngine:

    def __init__(self, model_path: str) -> None:
        self.model_path = Path(model_path)
        self._ready = False

    @log_call
    def load_model(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Modello non trovato: {self.model_path}")
        self._ready = True
        logger.info("Modello pronto: %s", self.model_path.name)

    @log_call
    def synthesize_to_wav(self, text: str, output_path: str) -> None:
        if not self._ready:
            raise RuntimeError("Modello non caricato. Chiamare load_model() prima.")

        out = Path(output_path)

        result = subprocess.run(
            ["piper", "--model", str(self.model_path), "--output_file", str(out)],
            input=text,
            text=True,
            capture_output=True,
        )

        if result.returncode != 0:
            raise RuntimeError(f"Piper CLI error:\n{result.stderr}")

        if not out.exists() or out.stat().st_size < 44:
            raise RuntimeError(f"File audio generato non valido: {out}")

        logger.info("Audio generato (%d bytes): %s", out.stat().st_size, out)