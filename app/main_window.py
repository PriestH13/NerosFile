from PySide6.QtWidgets import (QMainWindow,QSplitter,QWidget)
from app.sidebar import Sidebar
from PySide6.QtCore import Qt


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("NerosFile")
        self.resize(1200, 750)

        #Creation orientation horizontal splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        #Creation empty area
        self.content = QWidget()

        self.splitter.addWidget(Sidebar())
        self.splitter.addWidget(self.content)

        self.splitter.setSizes([220, 980])

        self.setCentralWidget(self.splitter)

