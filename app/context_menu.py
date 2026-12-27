from PySide6.QtWidgets import QMenu
from pathlib import Path

class ContextMenu(QMenu):
    def __init__(self, file_Path, parent=None):
        super().__init__(parent)

        self.file_path = Path (file_Path)

        self.open_action= self.addAction("Open")
        self.properties_action = self.addAction("Properties")
        self.rename_action= self.addAction("Rename")
        self.addSeparator()
        self.delete_action = self.addAction("Delete")
        self.copy_action = self.addAction("Copy")
        self.cut_action = self.addAction("Cut")
        self.paste_action = self.addAction("Paste")

