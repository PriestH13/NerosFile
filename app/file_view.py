from PySide6.QtWidgets import (QListWidget, QListWidgetItem)
from PySide6.QtCore import QSize, Qt


class FileView(QListWidget):
    def __init__(self):
        super().__init__()

        # Icon view
        self.setViewMode(QListWidget.ViewMode.IconMode)

        #Icon dimensions
        self.setIconSize(
            self.iconSize().expandedTo(
                self.iconSize()
            )
        )

        self.setGridSize(QSize(130, 110))

        #Resize
        self.setResizeMode(
            QListWidget.ResizeMode.Adjust
        )

        self.setFlow(
            QListWidget.Flow.LeftToRight
        )

        #Selection mode
        self.setSelectionMode(
            QListWidget.SelectionMode.SingleSelection
        )

        self.addItem("Documenti")
        self.addItem("Immagini")
        self.addItem("Download")
        self.addItem("Musica")
        self.addItem("Video")