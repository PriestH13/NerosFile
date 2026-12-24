from PySide6.QtWidgets import (QWidget, QVBoxLayout, QListWidget, QListWidgetItem)

class Sidebar(QWidget):
    def __init__(self):
        super().__init__()

        #Vertical layout
        self.layout = QVBoxLayout(self)

        self.places = QListWidget()

        self.places.addItem(QListWidgetItem("Home"))
        self.places.addItem(QListWidgetItem("Desktop"))
        self.places.addItem(QListWidgetItem("Documenti"))
        self.places.addItem(QListWidgetItem("Imnagini"))
        self.places.addItem(QListWidgetItem("Video"))
        self.places.addItem(QListWidgetItem("Musica"))

        self.layout.addWidget(self.places)

        self.setFixedWidth(200)

            