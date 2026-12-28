from PySide6.QtWidgets import QMainWindow, QPushButton,QSplitter, QVBoxLayout,QWidget,QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QShortcut, QKeySequence

from app.sidebar import Sidebar
from app.file_view import FileView
from app.address_bar import AddressBar
from app.toolbar import ToolBar



class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.address_bar = AddressBar()

        self.setWindowTitle("NerosFile")
        self.resize(1200, 750)

        self.central_widget = QWidget()
        self.status_bar = self.statusBar()
        #add cont bar
        self.items_label = QLabel()
        self.selection_label = QLabel()

        self.status_bar.addWidget(self.items_label)

        self.status_bar.addPermanentWidget(self.selection_label)
        self.main_layout = QVBoxLayout(self.central_widget)

        #Creation navigation bar
        self.navigation_layout = QVBoxLayout()

        self.back_button = QPushButton("← Back")
        self.forward_button = QPushButton("Forward →")
        self.home_button = QPushButton("Home")
        self.up_button = QPushButton("↑ Up")

        self.navigation_layout.addWidget(self.back_button)
        self.navigation_layout.addWidget(self.forward_button)
        self.navigation_layout.addWidget(self.home_button)
        self.navigation_layout.addWidget(self.up_button)

        self.navigation_layout.addWidget(self.address_bar)

        self.navigation_layout.addStretch()

        #Creation orientation horizontal splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        #Sidebar
        self.sidebar=Sidebar()
        self.sidebar.places.itemClicked.connect(self.open_sidebar_location)

        #Creation empty area
        self.file_view = FileView()

        self.toolbar = ToolBar(self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.toolbar)
        self.toolbar.sort_changed.connect(
        self.file_view.set_sorting)
        self.toolbar.sort_order_changed.connect(self.file_view.set_sort_order)
        
        #Creation sidebar + clicck
        self.splitter.addWidget(self.sidebar)
        self.splitter.addWidget(self.file_view)

        self.splitter.setSizes([220, 980])

        #back button home and forward button
        self.back_button.clicked.connect(self.file_view.go_back)
        self.forward_button.clicked.connect(self.file_view.go_forward)
        self.home_button.clicked.connect(self.file_view.go_home)
        self.up_button.clicked.connect(self.file_view.go_up)
        

        #add widget
        self.main_layout.addLayout(self.navigation_layout)
        self.main_layout.addWidget(self.splitter)

        self.setCentralWidget(self.central_widget)

        #Connect navigation signals
        self.file_view.navigation_changed.connect(self.update_navigation_buttons)
        self.update_navigation_buttons(
        self.file_view.history_index > 0,
        self.file_view.history_index < len(self.file_view.history) - 1)
        self.file_view.path_changed.connect(self.address_bar.update_path)
        self.address_bar.path_submitted.connect(self.file_view.load_directory)
        self.setup_shortcuts()

        self.file_view.itemSelectionChanged.connect(self.update_status_bar)
        self.file_view.path_changed.connect(lambda path: self.update_status_bar())

        self.update_status_bar()

    def update_navigation_buttons(self, can_go_back, can_go_forward):
        self.back_button.setEnabled(can_go_back)
        self.forward_button.setEnabled(can_go_forward)

    def setup_shortcuts(self):

        self.file_shortcuts=[]

        shortcuts= [
        ("Ctrl+C", self.file_view.copy_item),
        ("Ctrl+X", self.file_view.cut_item),
        ("Ctrl+V", self.file_view.paste_item),
        ("Ctrl+A", self.file_view.selectAll),
        ("F2", self.file_view.rename_selected_item),
        ("Delete", self.file_view.delete_selected_items),
        ("F5", lambda: self.file_view.load_directory(self.file_view.current_path,add_history=False)
         )
    ]
        for key,callback in shortcuts:
            shortcuts= QShortcut(QKeySequence(key), self.file_view)
            shortcuts.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            shortcuts.activated.connect(callback)
            self.file_shortcuts.append(shortcuts)
        navigation_shortcuts = [
        ("Alt+Left", self.file_view.go_back),
        ("Alt+Right", self.file_view.go_forward),
        ("Alt+Home", self.file_view.go_home),
        ("Ctrl+L", self.focus_address_bar),
        ("Ctrl+H", self.file_view.toggle_hidden_files),
        ("Ctrl+Shift+N", self.file_view.create_folder),
        ("Ctrl+Shift+T", self.file_view.create_file),
        ("Alt+Up", self.file_view.go_up)
        ]

        for key, callback in navigation_shortcuts:
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.activated.connect(callback)
            self.file_shortcuts.append(shortcut)

    def focus_address_bar(self):
        self.address_bar.setFocus()
        self.address_bar.selectAll()

    def open_sidebar_location(self, item):

        directory = item.data(Qt.ItemDataRole.UserRole)

        if directory:
            self.file_view.load_directory(directory)
    #COunt Status bar
    def update_status_bar(self):

        total_items = self.file_view.count()
        selected_items = len(self.file_view.selectedItems())

        self.items_label.setText(f"Items: {total_items}")

        self.selection_label.setText(f"Selected: {selected_items}")
            

