
from PySide6.QtWidgets import QListWidget, QListWidgetItem ,QMessageBox , QInputDialog, QApplication
from PySide6.QtCore import QSize, Qt , Signal, QUrl , QMimeDatabase, QFileInfo
from PySide6.QtGui import QIcon, QDesktopServices , QShortcut, QKeySequence
from pathlib import Path
from app.context_menu import ContextMenu
from datetime import datetime
from core.file_manager import FileManager
from core.clipboard_manager import ClipboardManager
from app.properties_dialog import PropertiesDialog
from app.selection_manager import SelectionManager
from core.navigation_manager import NavigationManager

class FileView(QListWidget):

    navigation_changed = Signal(bool,bool)
    path_changed = Signal(str)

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

    def __init__(self):
        super().__init__()


        self.file_manager= FileManager()
        self.sort_by = "name"
        self.sort_reverse = False
        self.clipboard_manager = ClipboardManager()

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
            menu.copy_action.triggered.connect(lambda: self.copy_item(item_path))
            menu.cut_action.triggered.connect(lambda: self.cut_item(item_path))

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
        new_name, confirmed = QInputDialog.getText(self, "Rename", "Insert new name", text=item_path.name)

        if not confirmed or not new_name.strip():
            return
        new_name = new_name.strip()
        new_path = item_path.with_name(new_name)
        if new_path.exists():
            QMessageBox.warning(self, "Error", "A file or folder with this name already exists.")
            return
        try:
            item_path.rename(new_path)
            self.load_directory(item_path.parent, add_history=False)
        except OSError as error:
            QMessageBox.warning(
                self,
                "Error",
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

        errors = []

        for item_path in selected_paths:
            try:
                self.file_manager.delete_item(item_path)

            except OSError as error:
                errors.append(f"{item_path.name}: {error}")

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

        self.clipboard_manager.copy_paths(selected_paths)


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

        self.clipboard_manager.cut_paths(selected_paths)




    def paste_item(self):

        clipboard_paths = self.clipboard_manager.get_paths()

        if not clipboard_paths:
            return

        operation = self.clipboard_manager.get_operation()

        errors = []
        remaining_paths = []

        for source in clipboard_paths:

            source = Path(source)
            destination = self.current_path / source.name

            try:
                # Prevent copying or moving. 
                if source.resolve() == destination.resolve():
                    continue

                # Prevent copying or moving a directory.
                if source.is_dir() and not source.is_symlink():

                    if destination.resolve().is_relative_to(source.resolve()):
                        errors.append(
                            f"{source.name}: Cannot place a folder inside itself."
                        )
                        if operation == "cut":
                            remaining_paths.append(source)
                        continue

                if operation == "cut":
                    self.file_manager.move_item(source, destination)

                else:
                    self.file_manager.copy_item(source, destination)

            except OSError as error:

                errors.append(f"{source.name}: {error}")

                if operation == "cut":
                    remaining_paths.append(source)

        if operation == "cut":

            if remaining_paths:
                self.clipboard_manager.cut_paths(remaining_paths)
            else:
                self.clipboard_manager.clear()

        self.load_directory(self.current_path, add_history=False)

        if errors:
            QMessageBox.warning(
                self,
                "File operation errors",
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