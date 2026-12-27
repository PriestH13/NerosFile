
from pathlib import Path

from PySide6.QtCore import QMimeData, QUrl
from PySide6.QtWidgets import QApplication


class ClipboardManager:

    def copy_paths(self, paths):
        mime_data = QMimeData()

        urls = [
            QUrl.fromLocalFile(str(Path(path).resolve()))
            for path in paths
        ]

        mime_data.setUrls(urls)

        QApplication.clipboard().setMimeData(mime_data)

    def get_paths(self):
        mime_data = QApplication.clipboard().mimeData()

        if not mime_data.hasUrls():
            return []

        return [
            Path(url.toLocalFile())
            for url in mime_data.urls()
            if url.isLocalFile()
        ]
