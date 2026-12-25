from PySide6.QtWidgets import (QMainWindow, QPushButton,QSplitter, QVBoxLayout,QWidget)
from PySide6.QtCore import Qt

from app.sidebar import Sidebar
from app.file_view import FileView



class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("NerosFile")
        self.resize(1200, 750)

        self.central_widget = QWidget()
        self.main_layout = QVBoxLayout(self.central_widget)

        #Creation navigation bar
        self.navigation_layout = QVBoxLayout()

        self.back_button = QPushButton("← Back")
        self.navigation_layout.addWidget(self.back_button)
        self.navigation_layout.addStretch()

        #Creation orientation horizontal splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        #Creation empty area
        self.file_view = FileView()

        self.splitter.addWidget(Sidebar())
        self.splitter.addWidget(self.file_view)

        self.splitter.setSizes([220, 980])

        self.setCentralWidget(self.splitter)

        #back button
        self.back_button.clicked.connect(self.file_view.go_back)

        #add widget
        self.main_layout.addLayout(self.navigation_layout)
        self.main_layout.addWidget(self.splitter)

        self.setCentralWidget(self.central_widget)