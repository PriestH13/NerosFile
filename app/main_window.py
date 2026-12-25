from PySide6.QtWidgets import (QMainWindow,QSplitter,QWidget)
from PySide6.QtCore import Qt

from app.sidebar import Sidebar
from app.file_view import FileView



class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("NerosFile")
        self.resize(1200, 750)

        #Creation orientation horizontal splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        #Creation empty area
        self.file_view = FileView()

        self.splitter.addWidget(Sidebar())
        self.splitter.addWidget(self.file_view)

        self.splitter.setSizes([220, 980])

        self.setCentralWidget(self.splitter)

