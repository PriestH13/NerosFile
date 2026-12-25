from PySide6.QtWidgets import (QListWidget, QListWidgetItem)
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon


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
        self.setIconSize(QSize(64, 64))

        self.setFlow(
            QListWidget.Flow.LeftToRight
        )

        #Selection mode
        self.setSelectionMode(
            QListWidget.SelectionMode.SingleSelection
        )

        documents = QListWidgetItem("Documenti")

        documents.setIcon(
            QIcon.fromTheme("folder-documents")
        )

        self.addItem(documents)
        images = QListWidgetItem("Immagini")
        images.setIcon(QIcon.fromTheme("folder-pictures"))
        self.addItem(images)

        # Create the Downloads item
        downloads = QListWidgetItem("Download")
        downloads.setIcon(QIcon.fromTheme("folder-download"))
        self.addItem(downloads)

        # Create the Music item
        music = QListWidgetItem("Musica")
        music.setIcon(QIcon.fromTheme("folder-music"))
        self.addItem(music)

        # Create the Videos item
        videos = QListWidgetItem("Video")
        videos.setIcon(QIcon.fromTheme("folder-videos"))
        self.addItem(videos)