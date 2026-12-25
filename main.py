import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication

from app.main_window import MainWindow

class NersoFileApp:
    def __init__(self):
        self.app = QApplication(sys.argv)

        self.app.setApplicationDisplayName("NersoFile")
        self.app.setStyle("Fusion")

        self.loadtheme()

        self.window = MainWindow()
        self.window.show()

    def loadtheme(self):
        theme_path = (
            Path(__file__).parent
            / "themes"
            / "theme_dark.qss"
        )

        if theme_path.exists():
            self.app.setStyleSheet(
                theme_path.read_text(encoding="utf-8")
            )

    def run(self):
        return self.app.exec()


if __name__ == "__main__":
    application = NersoFileApp()
    sys.exit(application.run())
