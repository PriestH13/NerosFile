
from PySide6.QtWidgets import QMenu
from pathlib import Path


class ContextMenu(QMenu):

    def __init__(self, file_path=None, parent=None):
        super().__init__(parent)

        self.file_path = Path(file_path) if file_path is not None else None

        self.open_action = self.addAction("Open")
        self.properties_action = self.addAction("Properties")
        self.rename_action = self.addAction("Rename")

        self.addSeparator()

        self.delete_action = self.addAction("Delete")
        self.copy_action = self.addAction("Copy")
        self.cut_action = self.addAction("Cut")

        self.paste_action = self.addAction("Paste")

        self.addSeparator()
        self.new_folder_action = self.addAction("New Folder")

        # Disable item-specific actions when clicking empty space.
        if self.file_path is None:
            self.open_action.setEnabled(False)
            self.properties_action.setEnabled(False)
            self.rename_action.setEnabled(False)
            self.delete_action.setEnabled(False)
            self.copy_action.setEnabled(False)
            self.cut_action.setEnabled(False)
