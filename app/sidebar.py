from PySide6.QtWidgets import (QWidget, QVBoxLayout, QListWidget, QListWidgetItem)

class Sidebar(QWidget):
    def __init__(self):
        super().__init__()

        #Vertical layout
        self.sidebar_layout = QVBoxLayout(self)

        self.places = QListWidget()

        self.places.addItem(QListWidgetItem("Home"))
        self.places.addItem(QListWidgetItem("Desktop"))
        self.places.addItem(QListWidgetItem("Scaricati"))
        self.places.addItem(QListWidgetItem("Documenti"))
        self.places.addItem(QListWidgetItem("Imnagini"))
        self.places.addItem(QListWidgetItem("Video"))
        self.places.addItem(QListWidgetItem("Musica"))
        

        self.sidebar_layout.addWidget(self.places)

        self.setMinimumWidth(180)
        self.setMaximumWidth(350)

            