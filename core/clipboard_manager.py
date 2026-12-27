
import sys
from pathlib import Path

from PySide6.QtCore import QMimeData, QUrl, QByteArray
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

    def cut_paths(self, paths):
        mime_data = QMimeData()

        urls = [
            QUrl.fromLocalFile(str(Path(path).resolve()))
            for path in paths
        ]

        mime_data.setUrls(urls)

        if sys.platform == "win32":
            mime_data.setData(
                'application/x-qt-windows-mime;value="Preferred DropEffect"',
                QByteArray(b"\x02\x00\x00\x00")
            )

        elif sys.platform.startswith("linux"):
            mime_data.setData(
                "application/x-kde-cutselection",
                QByteArray(b"1")
            )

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

    def get_operation(self):
        mime_data = QApplication.clipboard().mimeData()

        if sys.platform == "win32":
            format_name = (
                'application/x-qt-windows-mime;value="Preferred DropEffect"'
            )

            if mime_data.hasFormat(format_name):
                effect = bytes(mime_data.data(format_name))

                if len(effect) >= 4:
                    drop_effect = int.from_bytes(effect[:4], "little")

                    if drop_effect == 2:
                        return "cut"

        elif sys.platform.startswith("linux"):
            if mime_data.hasFormat("application/x-kde-cutselection"):
                return "cut"

        return "copy"

    def clear(self):
        QApplication.clipboard().clear()
