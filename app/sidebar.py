from PySide6.QtWidgets import QWidget, QVBoxLayout, QListWidget, QListWidgetItem
from pathlib import Path
from PySide6.QtCore import QStandardPaths, Qt


class Sidebar(QWidget):

    def __init__(self):
        super().__init__()

        #Vertical layout
        self.sidebar_layout = QVBoxLayout(self)

        self.places = QListWidget()

        locations=[
            ("Home", QStandardPaths.StandardLocation.HomeLocation),
            ("Desktop", QStandardPaths.StandardLocation.DesktopLocation),
            ("Scaricati", QStandardPaths.StandardLocation.DownloadLocation),
            ("Documenti", QStandardPaths.StandardLocation.DocumentsLocation),
            ("Immagini", QStandardPaths.StandardLocation.PicturesLocation),
            ("Video", QStandardPaths.StandardLocation.MoviesLocation),
            ("Musica", QStandardPaths.StandardLocation.MusicLocation),
            ]
        
        for name, location in locations:

            directory = QStandardPaths.writableLocation(location)

            if directory:
                item = QListWidgetItem(name)
                item.setData(
                    Qt.ItemDataRole.UserRole,
                    str(Path(directory))
                )

                self.places.addItem(item)

        self.sidebar_layout.addWidget(self.places)

        self.setMinimumWidth(180)
        self.setMaximumWidth(350)
            