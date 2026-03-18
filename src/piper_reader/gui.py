import logging
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QSlider,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from piper_reader.player import AudioPlayer
from piper_reader.tts import TTSEngine

logger = logging.getLogger(__name__)

_WAV_OUTPUT = "voce_bot.wav"


class _ModelLoader(QThread):
    finished = Signal()
    error    = Signal(str)

    def __init__(self, engine: TTSEngine) -> None:
        super().__init__()
        self._engine = engine

    def run(self) -> None:
        try:
            self._engine.load_model()
            self.finished.emit()
        except Exception as exc:
            self.error.emit(str(exc))


class _Synthesizer(QThread):
    finished = Signal()
    error    = Signal(str)

    def __init__(self, engine: TTSEngine, text: str, output: str) -> None:
        super().__init__()
        self._engine = engine
        self._text   = text
        self._output = output

    def run(self) -> None:
        try:
            self._engine.synthesize_to_wav(self._text, self._output)
            self.finished.emit()
        except Exception as exc:
            self.error.emit(str(exc))


class LettoreGUI(QMainWindow):

    def __init__(self, input_file: str, model_path: str) -> None:
        super().__init__()
        self.setWindowTitle("Piper TTS Reader")
        self.setMinimumSize(540, 360)

        icon_path = Path(__file__).parent.parent.parent / "assets" / "icon.png"
        if icon_path.exists():
            from PySide6.QtGui import QIcon
            self.setWindowIcon(QIcon(str(icon_path)))

        self._input_file  = Path(input_file)
        self._wav_output  = Path(_WAV_OUTPUT)
        self._model_path  = model_path

        self._tts    = TTSEngine(model_path)
        self._player = AudioPlayer()

        self._model_loader: _ModelLoader | None  = None
        self._synthesizer:  _Synthesizer | None  = None

        self._build_ui()
        self._start_model_load()

    def _build_ui(self) -> None:
        self.setStyleSheet("""
            QMainWindow { background: #1e1e2e; }
            QWidget#central { background: #1e1e2e; }
            QLabel#title {
                color: #cdd6f4;
                font-size: 18px;
                font-weight: 700;
                padding: 8px 0;
            }
            QLabel#file_label {
                color: #a6adc8;
                font-size: 12px;
            }
            QLabel#status {
                color: #89b4fa;
                font-size: 13px;
                padding: 4px 8px;
                background: #313244;
                border-radius: 6px;
            }
            QPushButton {
                background: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 8px;
                padding: 10px 18px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover    { background: #45475a; border-color: #89b4fa; }
            QPushButton:pressed  { background: #585b70; }
            QPushButton:disabled { color: #585b70; border-color: #313244; }
            QPushButton#play_btn {
                background: #89b4fa;
                color: #1e1e2e;
                border: none;
            }
            QPushButton#play_btn:hover   { background: #b4befe; }
            QPushButton#play_btn:pressed { background: #7287fd; }
            QProgressBar {
                background: #313244;
                border: none;
                border-radius: 4px;
                height: 6px;
                text-align: center;
            }
            QProgressBar::chunk { background: #89b4fa; border-radius: 4px; }
            QSlider::groove:horizontal {
                background: #313244;
                height: 4px;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #89b4fa;
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }
            QSlider::sub-page:horizontal { background: #89b4fa; border-radius: 2px; }
            QStatusBar { background: #181825; color: #6c7086; font-size: 11px; }
        """)

        central = QWidget(objectName="central")
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(24, 20, 24, 12)
        root_layout.setSpacing(16)

        title = QLabel("Piper TTS Reader", objectName="title")
        root_layout.addWidget(title)

        self._file_label = QLabel(
            f"📄  {self._input_file.name}", objectName="file_label"
        )
        root_layout.addWidget(self._file_label)

        self._progress = QProgressBar()
        self._progress.setRange(0, 0)
        self._progress.setFixedHeight(6)
        self._progress.setVisible(False)
        root_layout.addWidget(self._progress)

        self._status_label = QLabel("Inizializzazione…", objectName="status")
        self._status_label.setAlignment(Qt.AlignCenter)
        root_layout.addWidget(self._status_label)

        vol_row = QHBoxLayout()
        vol_label = QLabel("🔊")
        vol_label.setStyleSheet("color: #a6adc8; font-size: 14px;")
        self._volume_slider = QSlider(Qt.Horizontal)
        self._volume_slider.setRange(0, 100)
        self._volume_slider.setValue(80)
        self._volume_slider.setFixedWidth(160)
        self._volume_slider.valueChanged.connect(self._on_volume_changed)
        vol_row.addStretch()
        vol_row.addWidget(vol_label)
        vol_row.addWidget(self._volume_slider)
        root_layout.addLayout(vol_row)

        root_layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self._btn_file = QPushButton("📂  Apri file")
        self._btn_file.clicked.connect(self._on_open_file)

        self._btn_play = QPushButton("▶  Leggi")
        self._btn_play.setObjectName("play_btn")
        self._btn_play.setEnabled(False)
        self._btn_play.clicked.connect(self._on_play)

        self._btn_pause = QPushButton("⏸  Pausa")
        self._btn_pause.setEnabled(False)
        self._btn_pause.clicked.connect(self._on_pause)

        self._btn_restart = QPushButton("↺  Ricomincia")
        self._btn_restart.setEnabled(False)
        self._btn_restart.clicked.connect(self._on_restart)

        for btn in (self._btn_file, self._btn_play, self._btn_pause, self._btn_restart):
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn_row.addWidget(btn)

        root_layout.addLayout(btn_row)

        self._statusbar = QStatusBar()
        self.setStatusBar(self._statusbar)
        self._statusbar.showMessage("Pronto")

    def _set_status(self, text: str) -> None:
        self._status_label.setText(text)
        self._statusbar.showMessage(text)
        logger.debug("Status: %s", text)

    def _set_busy(self, busy: bool) -> None:
        self._progress.setVisible(busy)
        self._btn_play.setEnabled(not busy)

    def _start_model_load(self) -> None:
        self._set_status("Caricamento modello…")
        self._set_busy(True)
        self._model_loader = _ModelLoader(self._tts)
        self._model_loader.finished.connect(self._on_model_ready)
        self._model_loader.error.connect(self._on_error)
        self._model_loader.start()

    def _on_model_ready(self) -> None:
        self._set_busy(False)
        self._set_status("✔  Modello pronto")
        self._btn_play.setEnabled(True)

    def _on_open_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Seleziona file di testo", str(self._input_file.parent),
            "File di testo (*.txt);;Tutti i file (*)"
        )
        if path:
            self._input_file = Path(path)
            self._file_label.setText(f"📄  {self._input_file.name}")
            self._wav_output.unlink(missing_ok=True)
            self._btn_restart.setEnabled(False)

    def _on_play(self) -> None:
        if self._player.is_playing():
            self._player.resume()
            self._set_status("▶  Riproduzione ripresa")
            self._btn_pause.setEnabled(True)
            return
        self._synthesize_and_play()

    def _synthesize_and_play(self) -> None:
        if not self._input_file.exists():
            QMessageBox.critical(self, "Errore", f"File non trovato:\n{self._input_file}")
            return

        text = self._input_file.read_text(encoding="utf-8").strip()
        if not text:
            QMessageBox.warning(self, "Attenzione", "Il file di testo è vuoto.")
            return

        self._set_status("⚙  Sintesi vocale in corso…")
        self._set_busy(True)
        self._btn_pause.setEnabled(False)
        self._btn_restart.setEnabled(False)

        self._synthesizer = _Synthesizer(self._tts, text, str(self._wav_output))
        self._synthesizer.finished.connect(self._on_synthesis_done)
        self._synthesizer.error.connect(self._on_error)
        self._synthesizer.start()

    def _on_synthesis_done(self) -> None:
        self._set_busy(False)
        self._set_status("▶  In lettura…")
        self._player.play(str(self._wav_output))
        self._btn_pause.setEnabled(True)
        self._btn_restart.setEnabled(True)

    def _on_pause(self) -> None:
        if self._player.is_playing():
            self._player.pause()
            self._set_status("⏸  Pausa")
        else:
            self._player.resume()
            self._set_status("▶  Ripresa")

    def _on_restart(self) -> None:
        if not self._wav_output.exists():
            self._on_play()
            return
        self._player.stop()
        self._player.play(str(self._wav_output))
        self._set_status("↺  Ripartito dall'inizio")

    def _on_volume_changed(self, value: int) -> None:
        import pygame
        pygame.mixer.music.set_volume(value / 100)

    def _on_error(self, message: str) -> None:
        self._set_busy(False)
        self._set_status("✘  Errore")
        QMessageBox.critical(self, "Errore", message)
        logger.error("GUI error: %s", message)
