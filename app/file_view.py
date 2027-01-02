
from PySide6.QtWidgets import QListWidget, QListWidgetItem ,QMessageBox , QInputDialog, QApplication
from PySide6.QtCore import QSize, Qt , Signal, QUrl , QMimeDatabase, QFileInfo, QMimeData, QObject, QRunnable, QThreadPool
from PySide6.QtGui import QIcon, QDesktopServices , QShortcut, QKeySequence , QPixmap , QImageReader, QPixmapCache,QImage
from pathlib import Path
from app.context_menu import ContextMenu
from datetime import datetime

from core.file_manager import FileManager
from app.properties_dialog import PropertiesDialog
from app.selection_manager import SelectionManager
from core.navigation_manager import NavigationManager
from core.file_transfer_manager import FileTransferManager

class ThumbnailSignals(QObject):
    finished = Signal(object, str, int, QImage)

class ThumbnailWorker(QRunnable):

    def __init__(self, file_path, generation):
        super().__init__()

        self.file_path = str(file_path)
        self.generation = generation
        self.signals = ThumbnailSignals()

    def run(self):

        reader = QImageReader(self.file_path)
        original_size = reader.size()

        if original_size.isValid():
            scaled_size = original_size.scaled(
                QSize(64, 64),
                Qt.AspectRatioMode.KeepAspectRatio
            )

            reader.setScaledSize(scaled_size)
            
        image = reader.read()

        self.signals.finished.emit(
            self,
            self.file_path,
            self.generation,
            image
        )

class FileView(QListWidget):

    navigation_changed = Signal(bool,bool)
    path_changed = Signal(str)

    def mimeData(self, items):

        mime_data = QMimeData()

        urls = [
            QUrl.fromLocalFile(
                str(Path(item.data(Qt.ItemDataRole.UserRole)).absolute())
            )
            for item in items
        ]

        mime_data.setUrls(urls)

        return mime_data

    #Get file icon with QMimeDatabase.
    def get_file_icon(self, file_path):

        mime_type = self.mime_database.mimeTypeForFile(
            str(file_path),
            QMimeDatabase.MatchMode.MatchExtension
        )

        icon_name = mime_type.iconName()

        icon = QIcon.fromTheme(icon_name)

        if icon.isNull():
            icon = QIcon.fromTheme(mime_type.genericIconName())

        if icon.isNull():
            icon = QIcon.fromTheme("application-octet-stream")

        return icon

    def get_thumbnail(self, file_path):

        file_path = Path(file_path)

        try:
            cache_key = f"{file_path.resolve()}_{file_path.stat().st_mtime_ns}"
        except OSError:
            return self.get_file_icon(file_path)
        
        cached_pixmap = QPixmapCache.find(cache_key)

        if cached_pixmap is not None:
            return QIcon(cached_pixmap)

        reader = QImageReader(str(file_path))
        original_size = reader.size()

        if original_size.isValid():
            scaled_size = original_size.scaled(
                QSize(64, 64),
                Qt.AspectRatioMode.KeepAspectRatio
            )
            reader.setScaledSize(scaled_size)

        image = reader.read()

        if image.isNull():
            return self.get_file_icon(file_path)

        pixmap = QPixmap.fromImage(image)

        QPixmapCache.insert(cache_key, pixmap)

        return QIcon(pixmap)

    def update_thumbnail(self, worker, file_path, generation, image):

        self.thumbnail_workers.discard(worker)

        if generation != self.thumbnail_generation:
            return

        item = self.thumbnail_items.get(file_path)

        if item is None or image.isNull():
            return

        pixmap = QPixmap.fromImage(image)

        try:
            cache_key = f"{Path(file_path).resolve()}_{Path(file_path).stat().st_mtime_ns}"
        except OSError:
            return

        QPixmapCache.insert(cache_key, pixmap)
        item.setIcon(QIcon(pixmap))
        self.viewport().update(self.visualItemRect(item))

    def request_thumbnail(self, file_path, item):

        file_path = Path(file_path)

        try:
            cache_key = f"{file_path.resolve()}_{file_path.stat().st_mtime_ns}"
        except OSError:
            item.setIcon(self.get_file_icon(file_path))
            return

        cached_pixmap = QPixmapCache.find(cache_key)

        if cached_pixmap is not None:
            item.setIcon(QIcon(cached_pixmap))
            return

        item.setIcon(self.get_file_icon(file_path))

        self.thumbnail_items[str(file_path)] = item

        worker = ThumbnailWorker(
            file_path,
            self.thumbnail_generation
        )

        self.thumbnail_workers.add(worker)
        worker.signals.finished.connect(self.update_thumbnail)
        self.thumbnail_pool.start(worker)

    def __init__(self):
        super().__init__()

        QPixmapCache.setCacheLimit(100 * 1024)  #100 MB
        self.thumbnail_pool = QThreadPool.globalInstance()
        self.thumbnail_workers = set()
        self.thumbnail_generation = 0
        self.thumbnail_items = {}

        self.file_manager= FileManager()
        self.sort_by = "name"
        self.sort_reverse = False
        self.transfer_manager = FileTransferManager()
        self.clipboard_manager = self.transfer_manager.clipboard_manager
        #context menu.
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        self.mime_database = QMimeDatabase()

        #History.
        self.navigation_manager = NavigationManager()

        # Icon view.
        self.setViewMode(QListWidget.ViewMode.IconMode)

        #Icon dimensions.
        self.setIconSize(QSize(64, 64))
        self.setGridSize(QSize(130, 110))

        #Resize.
        self.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.setFlow(QListWidget.Flow.LeftToRight)

        #Selection mode.
        self.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        # Drag and Drop configuration
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDragDropMode(QListWidget.DragDropMode.DragDrop)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)

        self.itemDoubleClicked.connect(self.open_folder)

        self.show_hidden_files = False
        self.selection_manager = SelectionManager()

        self.load_directory(Path.home())
   


    #Read directory.
   
    def load_directory(self, path, add_history=True):

        path = Path(path).expanduser()

        try:
            if not path.is_dir():
                QMessageBox.warning(
                    self,
                    "Error",
                    "The specified directory does not exist or is not a folder."
                )
                return False

            entries = self.file_manager.get_directory_contents(path)

            entries = self.file_manager.sort_items(
                entries,
                self.sort_by,
                self.sort_reverse
)

            # Filter hidden files
            entries = [
                entry for entry in entries
                if self.show_hidden_files or not QFileInfo(str(entry)).isHidden()
            ]

        except PermissionError as error:
            QMessageBox.warning(
                self,
                "Permission denied",
                f"You do not have permission to access this folder:\n{error}"
            )
            return False

        except OSError as error:
            QMessageBox.critical(
                self,
                "Error",
                f"Unable to access the directory:\n{error}"
            )
            return False

        # Update navigation history
        if add_history:
            self.navigation_manager.add_path(path)

        self.thumbnail_generation += 1
        self.thumbnail_items.clear()


        self.clear()

        # Load directory contents
        for entry in entries:

            item = QListWidgetItem(entry.name)

            if entry.is_dir():
                item.setIcon(QIcon.fromTheme("folder"))

            elif entry.is_file():
                item.setIcon(self.get_file_icon(entry))

            else:
                continue

            item.setData(
                Qt.ItemDataRole.UserRole,
                str(entry)
            )

            self.addItem(item)
            if entry.is_file():
                item.setIcon(self.get_thumbnail(entry))

        # Update current directory
        self.current_path = path

        # Notify navigation changes
        self.navigation_changed.emit(self.navigation_manager.can_go_back(),
        self.navigation_manager.can_go_forward())

        self.path_changed.emit(str(path))

        return True



    #Open folder.
    def open_folder(self, item):
        item_path = Path(item.data(Qt.ItemDataRole.UserRole))
        if item_path.is_dir():
            self.load_directory(item_path)
        elif item_path.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(item_path)))

    #context menu part.

    def show_context_menu(self, position):

        item = self.itemAt(position)

        if item is not None:

            if not item.isSelected():
                self.clearSelection()
                item.setSelected(True)

            self.setCurrentItem(item)

            item_path = Path(item.data(Qt.ItemDataRole.UserRole))

        else:
            item_path = None

        menu = ContextMenu(item_path, self)

        if item is not None:

            menu.open_action.triggered.connect(lambda: self.open_folder(item))
            menu.properties_action.triggered.connect(lambda: self.show_properties(item_path))
            menu.rename_action.triggered.connect(lambda: self.rename_item(item_path))
            menu.delete_action.triggered.connect(self.delete_selected_items)
            menu.copy_action.triggered.connect(lambda checked=False: self.copy_item())
            menu.cut_action.triggered.connect(lambda checked=False: self.cut_item())

        menu.paste_action.setEnabled(bool(self.clipboard_manager.get_paths()))
        menu.paste_action.triggered.connect(self.paste_item)
        menu.select_all_action.triggered.connect(self.selectAll)
        menu.new_folder_action.triggered.connect(self.create_folder)
        menu.new_file_action.triggered.connect(self.create_file)
        menu.invert_selection_action.triggered.connect(self.invert_selection)

        #It must always be in the last position.
        menu.exec(self.viewport().mapToGlobal(position))

    #Add propeties menu.
    def show_properties(self, item_path):

        try:
            dialog = PropertiesDialog(item_path, self)
            dialog.exec()

        except OSError as error:
            QMessageBox.warning(
                self,
                "Properties error",
                f"Unable to read properties:\n{error}"
            )


    #Add rename.
    def rename_item(self, item_path):

        new_name, confirmed = QInputDialog.getText(
            self,
            "Rename",
            "Insert new name",
            text=item_path.name
        )

        if not confirmed or not new_name.strip():
            return

        try:
            self.file_manager.rename_item(
                item_path,
                new_name.strip()
            )

            self.load_directory(
                item_path.parent,
                add_history=False
            )

        except (OSError, ValueError) as error:
            QMessageBox.warning(
                self,
                "Rename error",
                f"Unable to rename the item:\n{error}"
            )

    def rename_selected_item(self):

        selected_items = self.selectedItems()

        if len(selected_items) != 1:
            return

        item_path = Path(selected_items[0].data(Qt.ItemDataRole.UserRole))

        self.rename_item(item_path)
            
    #multiple-item deletion
    def delete_selected_items(self):

        selected_paths = [
            Path(item.data(Qt.ItemDataRole.UserRole))
            for item in self.selectedItems()
        ]

        if not selected_paths:
            return

        confirmation = QMessageBox.question(
            self,
            "Confirm deletion",
            f"Do you want to permanently delete {len(selected_paths)} elements, including all folder contents?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        errors = self.file_manager.delete_items(selected_paths)

        self.load_directory(self.current_path, add_history=False)

        if errors:
            QMessageBox.warning(
                self,
                "Deletion errors",
                "\n".join(errors)
            )

    #Add copy and cut

    def copy_item(self, item_path=None):

        if item_path is not None:
            selected_paths = [Path(item_path)]
        else:
            selected_paths = [
                Path(item.data(Qt.ItemDataRole.UserRole))
                for item in self.selectedItems()
            ]

        if not selected_paths:
            return

        self.transfer_manager.copy(selected_paths)


    def cut_item(self, item_path=None):

        if item_path is not None:
            selected_paths = [Path(item_path)]
        else:
            selected_paths = [
                Path(item.data(Qt.ItemDataRole.UserRole))
                for item in self.selectedItems()
            ]

        if not selected_paths:
            return

        self.transfer_manager.cut(selected_paths)




    def paste_item(self):

        errors = self.transfer_manager.paste(self.current_path)

        self.load_directory(self.current_path, add_history=False)

        if errors:
            QMessageBox.warning(
                self,
                "File operation errors",
                "\n".join(errors)
            )

    
    def dragEnterEvent(self, event):

        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()


    def dragMoveEvent(self, event):

        if not event.mimeData().hasUrls():
            event.ignore()
            return

        item = self.itemAt(event.position().toPoint())

        if item is None:
            event.acceptProposedAction()
            return

        destination = Path(
            item.data(Qt.ItemDataRole.UserRole)
        )

        if destination.is_dir():
            event.acceptProposedAction()
        else:
            event.ignore()


    def dropEvent(self, event):

        if not event.mimeData().hasUrls():
            event.ignore()
            return

        item = self.itemAt(event.position().toPoint())

        if item is not None:
            destination_directory = Path(
                item.data(Qt.ItemDataRole.UserRole)
            )
        else:
            destination_directory = self.current_path

        if not destination_directory.is_dir():
            event.ignore()
            return

        paths = [
            Path(url.toLocalFile())
            for url in event.mimeData().urls()
            if url.isLocalFile()
        ]

        if not paths:
            event.ignore()
            return

        if event.keyboardModifiers() & Qt.KeyboardModifier.ControlModifier:
            operation = "copy"
        else:
            operation = "cut"

        errors, remaining_paths = self.transfer_manager.transfer(
            paths,
            destination_directory,
            operation
        )

        event.setDropAction(
            Qt.DropAction.CopyAction
            if operation == "copy"
            else Qt.DropAction.MoveAction
        )
        event.accept()

        self.load_directory(
            self.current_path,
            add_history=False
        )

        if errors:
            QMessageBox.warning(
                self,
                "Drag and Drop errors",
                "\n".join(errors)
            )
        
    
    #Add Back. ←
    def go_back(self):

        previous_path = self.navigation_manager.get_previous_path()

        if previous_path is None:
            return

        if self.load_directory(previous_path, add_history=False):
            self.navigation_manager.go_back()

            self.navigation_changed.emit(
                self.navigation_manager.can_go_back(),
                self.navigation_manager.can_go_forward()
            )


    #Add  Forward. →
    def go_forward(self):

        next_path = self.navigation_manager.get_next_path()

        if next_path is None:
            return

        if self.load_directory(next_path, add_history=False):
            self.navigation_manager.go_forward()

            self.navigation_changed.emit(
                self.navigation_manager.can_go_back(),
                self.navigation_manager.can_go_forward()
            )
    #Add go up ↑      
    def go_up(self):

        parent_directory = self.current_path.parent

        if parent_directory == self.current_path:
            return

        self.load_directory(parent_directory)

    #Add Button Home.
    def go_home(self):
        
        self.load_directory(Path.home())

    def toggle_hidden_files(self):

        self.show_hidden_files = not self.show_hidden_files

        self.load_directory(self.current_path,add_history=False)

    def set_sorting(self, sort_by):

        self.sort_by = sort_by

        self.load_directory(self.current_path,add_history=False)


    def set_sort_order(self, reverse):

        self.sort_reverse = reverse

        self.load_directory(self.current_path,add_history=False)

    def create_folder(self):

        folder_name, confirmed = QInputDialog.getText(
            self,
            "New Folder",
            "Enter folder name:"
        )

        if not confirmed or not folder_name.strip():
            return

        folder_name = folder_name.strip()

        try:
            self.file_manager.create_folder(
                self.current_path,
                folder_name
            )

            self.load_directory(
                self.current_path,
                add_history=False
            )

        except (OSError, ValueError) as error:
            QMessageBox.warning(
                self,
                "Folder creation error",
                f"Unable to create folder:\n{error}"
            )
    def create_file(self):

        file_name, confirmed = QInputDialog.getText(
            self,
            "New File",
            "Enter file name:"
        )

        if not confirmed or not file_name.strip():
            return

        file_name = file_name.strip()

        try:
            self.file_manager.create_file(self.current_path,file_name)

            self.load_directory(self.current_path,add_history=False)

        except (OSError, ValueError) as error:
            QMessageBox.warning(
                self,
                "File creation error",
                f"Unable to create file:\n{error}"
            )

    def invert_selection(self):
        self.selection_manager.invert_selection(self)

    @property
    def history(self):
        return self.navigation_manager.history

    @property
    def history_index(self):
        return self.navigation_manager.history_index