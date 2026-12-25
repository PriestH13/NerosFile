from PySide6.QtWidgets import (QListWidget, QListWidgetItem)
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from pathlib import Path


class FileView(QListWidget):
    def __init__(self):
        super().__init__()

        # Icon view
        self.setViewMode(QListWidget.ViewMode.IconMode)

        #Icon dimensions
        self.setIconSize(QSize(64, 64))
        self.setGridSize(QSize(130, 110))

        #Resize
        self.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.setFlow(QListWidget.Flow.LeftToRight)

        #Selection mode
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.itemDoubleClicked.connect(self.open_folder)
        self.load_directory(Path.home())

    #Read directory
    def load_directory(self, path):

        self.clear()

        for folder in sorted(path.iterdir(), key=lambda p: p.name.lower()):
            if folder.is_dir():
                item = QListWidgetItem(folder.name)
                item.setIcon(QIcon.fromTheme("folder"))

                item.setData(Qt.ItemDataRole.UserRole, str(folder))

                self.addItem(item)
    #Open folder-
    def open_folder(self, item):
        folder_path= Path(item.data(Qt.ItemDataRole.UserRole))

        if folder_path.is_dir():
            self.load_directory(folder_path)