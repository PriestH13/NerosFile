from PySide6.QtWidgets import QMainWindow, QPushButton,QSplitter, QVBoxLayout,QWidget,QLabel,QTabWidget, QFrame, QSizePolicy
from PySide6.QtCore import Qt , QSize
from PySide6.QtGui import QShortcut, QKeySequence ,QPixmap, QImageReader
from PySide6.QtPdf import QPdfDocument

from app.sidebar import Sidebar
from app.file_view import FileView
from app.address_bar import AddressBar
from app.toolbar import ToolBar

from pathlib import Path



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

        for button in (
            self.back_button,
            self.forward_button,
            self.home_button,
            self.up_button
        ):
            button.setMaximumHeight(30)

        self.navigation_layout.addWidget(self.address_bar)

        #Creation orientation horizontal splitter
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        #Sidebar
        self.sidebar=Sidebar()
        self.sidebar.places.itemClicked.connect(self.open_sidebar_location)

        #Creation empty area
        self.file_view = FileView()

        self.preview_panel = QFrame()
        self.preview_panel.setMinimumWidth(200)
        self.preview_panel.setMaximumWidth(350)

        self.preview_layout = QVBoxLayout(self.preview_panel)

        self.preview_title = QLabel("Preview")
        self.preview_content = QLabel("Select a file to preview")
        self.pdf_document = QPdfDocument(self)

        self.preview_content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_content.setWordWrap(True)
        self.preview_content.setMinimumSize(150, 150)

        self.preview_content.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)

        self.preview_layout.addWidget(self.preview_title)
        self.preview_layout.addWidget(self.preview_content, 1)
        self.preview_layout.addStretch()

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)

        self.tabs.tabCloseRequested.connect(self.close_tab)

        self.tabs.addTab(self.file_view, "Home")

        self.toolbar = ToolBar(self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.toolbar)
        
        self.tabs.currentChanged.connect(self.on_current_tab_changed)

        self.toolbar.sort_changed.connect(lambda sort_by: self.file_view.set_sorting(sort_by))
        self.toolbar.sort_order_changed.connect(lambda reverse: self.file_view.set_sort_order(reverse))
        
        #Creation sidebar + clicck
        self.splitter.addWidget(self.sidebar)
        self.splitter.addWidget(self.tabs)
        self.splitter.addWidget(self.preview_panel)

        self.splitter.setSizes([220, 780, 200])

        #back button home and forward button
        self.back_button.clicked.connect(lambda: self.file_view.go_back())        
        self.forward_button.clicked.connect(lambda: self.file_view.go_forward())     
        self.home_button.clicked.connect(lambda: self.file_view.go_home())       
        self.up_button.clicked.connect(lambda: self.file_view.go_up())        

        #add widget
        self.main_layout.addLayout(self.navigation_layout)
        self.main_layout.addWidget(self.splitter)

        self.setCentralWidget(self.central_widget)

        #Connect navigation signals
        self.file_view.navigation_changed.connect(lambda back, forward:self.update_navigation_for_view(self.file_view, back, forward))
        self.update_navigation_buttons(
        self.file_view.history_index > 0,
        self.file_view.history_index < len(self.file_view.history) - 1)
        self.file_view.path_changed.connect(self.address_bar.update_path)
        self.address_bar.path_submitted.connect(lambda path: self.file_view.load_directory(path))        
        self.setup_shortcuts()

        self.file_view.itemSelectionChanged.connect(self.update_status_bar)
        self.file_view.path_changed.connect(lambda path: self.update_status_bar())
        self.file_view.itemSelectionChanged.connect(self.show_preview)

        self.update_status_bar()

    
    def new_tab(self, path=None):

        file_view = FileView()

        if path is not None:
            file_view.load_directory(path)

        index = self.tabs.addTab(
            file_view,
            file_view.current_path.name or str(file_view.current_path)
        )

        file_view.navigation_changed.connect(
            lambda back, forward, view=file_view:
            self.update_navigation_for_view(view, back, forward)
        )

        file_view.path_changed.connect(
            lambda path, view=file_view:
            self.update_tab_path(view, path)
        )

        file_view.itemSelectionChanged.connect(
            lambda view=file_view:
            self.update_selection_for_view(view)
        )

        self.tabs.setCurrentIndex(index)


    def close_tab(self, index):

        if self.tabs.count() <= 1:
            return

        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        widget.deleteLater()


    def on_current_tab_changed(self, index):

        if index < 0:
            return

        self.file_view = self.tabs.widget(index)

        self.address_bar.update_path(
            str(self.file_view.current_path)
        )

        self.update_navigation_buttons(
            self.file_view.navigation_manager.can_go_back(),
            self.file_view.navigation_manager.can_go_forward()
        )

        self.update_status_bar()

        self.toolbar.sort_combo.blockSignals(True)

        sort_index = self.toolbar.sort_combo.findData(self.file_view.sort_by)

        if sort_index >= 0:
            self.toolbar.sort_combo.setCurrentIndex(sort_index)

        self.toolbar.sort_combo.blockSignals(False)

        self.toolbar.sort_button.blockSignals(True)

        self.toolbar.sort_button.setChecked(self.file_view.sort_reverse)

        self.toolbar.sort_button.setText(
            "Descending ↓" if self.file_view.sort_reverse
            else "Ascending ↑"
        )

        self.toolbar.sort_button.blockSignals(False)
        self.show_preview()


    def update_tab_path(self, view, path):

        index = self.tabs.indexOf(view)

        if index >= 0:
            directory = Path(path)
            self.tabs.setTabText(
                index,
                directory.name or str(directory)
            )

        if view is self.file_view:
            self.address_bar.update_path(path)


    def update_navigation_for_view(self, view, back, forward):

        if view is self.file_view:
            self.update_navigation_buttons(back, forward)


    def update_selection_for_view(self, view):

        if view is self.file_view:
            self.update_status_bar()
            self.show_preview()

    def update_navigation_buttons(self, can_go_back, can_go_forward):
        self.back_button.setEnabled(can_go_back)
        self.forward_button.setEnabled(can_go_forward)

    def setup_shortcuts(self):

        self.file_shortcuts = []

        shortcuts = [
            ("Ctrl+C", lambda: self.file_view.copy_item()),
            ("Ctrl+X", lambda: self.file_view.cut_item()),
            ("Ctrl+V", lambda: self.file_view.paste_item()),
            ("Ctrl+A", lambda: self.file_view.selectAll()),
            ("F2", lambda: self.file_view.rename_selected_item()),
            ("Delete", lambda: self.file_view.delete_selected_items()),
            (
                "F5",
                lambda: self.file_view.load_directory(
                    self.file_view.current_path,
                    add_history=False
                )
            )
        ]

        navigation_shortcuts = [
            ("Alt+Left", lambda: self.file_view.go_back()),
            ("Alt+Right", lambda: self.file_view.go_forward()),
            ("Alt+Home", lambda: self.file_view.go_home()),
            ("Ctrl+L", self.focus_address_bar),
            ("Ctrl+H", lambda: self.file_view.toggle_hidden_files()),
            ("Ctrl+Shift+N", lambda: self.file_view.create_folder()),
            ("Ctrl+Shift+T", lambda: self.file_view.create_file()),
            ("Alt+Up", lambda: self.file_view.go_up()),
            ("Ctrl+T", self.new_tab),
            ("Ctrl+W", lambda: self.close_tab(self.tabs.currentIndex()))
        ]

        for key, callback in shortcuts + navigation_shortcuts:

            shortcut = QShortcut(
                QKeySequence(key),
                self
            )

            shortcut.setContext(
                Qt.ShortcutContext.WindowShortcut
            )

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
            

    def show_preview(self):
        self.preview_pixmap = QPixmap()

        self.preview_content.clear()

        selected_items = self.file_view.selectedItems()

        if len(selected_items) != 1:
            self.preview_content.setText("Select one image")
            return

        file_path = Path(
            selected_items[0].data(Qt.ItemDataRole.UserRole)
        )

        if not file_path.is_file():
            self.preview_content.setText("No preview available")
            return
        # PDF preview
        if file_path.suffix.lower() == ".pdf":

            error = self.pdf_document.load(str(file_path))

            if error != QPdfDocument.Error.None_:
                self.preview_content.setText("Unable to load PDF")
                return

            if self.pdf_document.pageCount() == 0:
                self.preview_content.setText("Empty PDF")
                return

            page_image = self.pdf_document.render(
                0,
                QSize(600, 800)
            )

            if page_image.isNull():
                self.preview_content.setText("Unable to render PDF")
                return

            self.preview_pixmap = QPixmap.fromImage(page_image)

            self.preview_content.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.update_preview_size()

            return

        if file_path.suffix.lower() in (".txt", ".md", ".py", ".json", ".log", ".csv"):
            try:
                with file_path.open("r", encoding="utf-8", errors="replace") as file:
                    content = file.read(10000)

                self.preview_content.setText(content)
                self.preview_content.setAlignment(
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
                )
                return

            except OSError:
                self.preview_content.setText("Unable to read file")
                return

        # Image preview
        reader = QImageReader(str(file_path))

        if not reader.canRead():
            self.preview_content.setText("Preview not available")
            return

        image = reader.read()

        if image.isNull():
            self.preview_content.setText("Unable to load image")
            return

        self.preview_pixmap = QPixmap.fromImage(image)

        self.preview_content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.update_preview_size()

    def resizeEvent(self, event):

        super().resizeEvent(event)
        self.update_preview_size()

    def update_preview_size(self):

        if not hasattr(self, "preview_pixmap"):
            return

        if self.preview_pixmap.isNull():
            return

        self.preview_content.setPixmap(
            self.preview_pixmap.scaled(self.preview_content.contentsRect().size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))