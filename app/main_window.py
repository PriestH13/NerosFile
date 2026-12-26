from PySide6.QtWidgets import (QMainWindow, QPushButton,QSplitter, QVBoxLayout,QWidget)
from PySide6.QtCore import Qt

from app.sidebar import Sidebar
from app.file_view import FileView
from app.address_bar import AddressBar



class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.address_bar = AddressBar()

        self.setWindowTitle("NerosFile")
        self.resize(1200, 750)

        self.central_widget = QWidget()
        self.main_layout = QVBoxLayout(self.central_widget)

        #Creation navigation bar
        self.navigation_layout = QVBoxLayout()

        self.back_button = QPushButton("← Back")
        self.forward_button = QPushButton("Forward →")
        self.home_button = QPushButton("Home")

        self.navigation_layout.addWidget(self.back_button)
        self.navigation_layout.addWidget(self.forward_button)
        self.navigation_layout.addWidget(self.home_button)
        self.navigation_layout.addWidget(self.address_bar)

        self.navigation_layout.addStretch()

        #Creation orientation horizontal splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        #Creation empty area
        self.file_view = FileView()

        self.splitter.addWidget(Sidebar())
        self.splitter.addWidget(self.file_view)

        self.splitter.setSizes([220, 980])

        self.setCentralWidget(self.splitter)

        #back button home and forward button
        self.back_button.clicked.connect(self.file_view.go_back)
        self.forward_button.clicked.connect(self.file_view.go_forward)
        self.home_button.clicked.connect(self.file_view.go_home)

        #add widget
        self.main_layout.addLayout(self.navigation_layout)
        self.main_layout.addWidget(self.splitter)

        self.setCentralWidget(self.central_widget)

        #Connect navigation signals
        self.file_view.navigation_changed.connect(self.update_navigation_buttons)
        self.update_navigation_buttons(
            self.file_view.history_index > 0,
            self.file_view.history_index < len(self.file_view.history) - 1
        )
        self.file_view.path_changed.connect(self.address_bar.update_path)
        self.address_bar.path_submitted.connect(self.file_view.load_directory)

    def update_navigation_buttons(self, can_go_back, can_go_forward):
        self.back_button.setEnabled(can_go_back)
        self.forward_button.setEnabled(can_go_forward)