import argparse
from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication

from piper_reader.gui   import LettoreGUI
from piper_reader.utils import setup_logging


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="piper-reader")
    p.add_argument("-i", "--input",  default="testo.txt")
    p.add_argument("-m", "--model",  default="it_IT-riccardo-x_low.onnx")
    p.add_argument("-d", "--debug",  action="store_true")
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    setup_logging(debug=args.debug)

    app = QApplication(sys.argv)
    app.setApplicationName("Piper TTS Reader")
    app.setApplicationDisplayName("Piper TTS Reader")

    icon_path = Path(__file__).parent / "assets" / "icon.png"
    if icon_path.exists():
        from PySide6.QtGui import QIcon
        icon = QIcon(str(icon_path))
        app.setWindowIcon(icon)

        if sys.platform == "darwin":
            try:
                from AppKit import NSApplication, NSImage
                ns_app = NSApplication.sharedApplication()
                ns_image = NSImage.alloc().initWithContentsOfFile_(str(icon_path))
                ns_app.setApplicationIconImage_(ns_image)
            except ImportError:
                pass

    if sys.platform == "darwin":
        from PySide6.QtCore import Qt
        app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = LettoreGUI(args.input, args.model)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
