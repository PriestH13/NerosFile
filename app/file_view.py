import shutil

from PySide6.QtWidgets import QListWidget, QListWidgetItem ,QMessageBox , QInputDialog
from PySide6.QtCore import QSize, Qt , Signal, QUrl , QMimeDatabase
from PySide6.QtGui import QIcon, QDesktopServices
from pathlib import Path
from app.context_menu import ContextMenu
from datetime import datetime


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

        #context menu.
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        self.mime_database = QMimeDatabase()

        #History.
        self.history=[]
        self.history_index=-1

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
        self.load_directory(Path.home())
        # Clipboard.
        self.clipboard_paths = []
        self.clipboard_operation = None

    #Read directory.
    def load_directory(self, path, add_history=True):
        path = Path(path)
        if not path.is_dir():
            QMessageBox.warning(self, "Error", "The specified directory does not exist or is not a folder.")
            return
        try:
            folders=sorted(path.iterdir(), key=lambda p:(not p.is_dir(), p.name.lower()))

        except PermissionError as error:
            QMessageBox.warning(
                self,
                "Permission denied",
                f"You do not have permission to access this folder:\n{error}"
            )
            return    
        
        except OSError as error:
            QMessageBox.critical(
            self,"Error",f"Unable to access the directory:\n{error}")

            return

        if add_history:
            self.history = self.history[: self.history_index + 1]
            self.history.append(path)
            self.history_index += 1

        self.clear()

        #Detection forder and file.
        for folder in folders:
            item= QListWidgetItem(folder.name)

            if folder.is_dir():
                item.setIcon(QIcon.fromTheme("folder"))
            elif folder.is_file():
                item.setIcon(self.get_file_icon(folder))
            else:
                continue
            item.setData(Qt.ItemDataRole.UserRole, str(folder))
            self.addItem(item)


        self.navigation_changed.emit(
            self.history_index>0,
            self.history_index < len(self.history) - 1
        )
        self.path_changed.emit(str(path))
        self.current_path = path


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
        if item is None:
            return
        if not item.isSelected():
            self.clearSelection()
            item.isSelected(True)
            
        self.setCurrentItem(item)

        item_path = Path(item.data(Qt.ItemDataRole.UserRole))
        menu=ContextMenu(item_path, self)
        menu.open_action.triggered.connect(lambda: self.open_folder(item))
        menu.properties_action.triggered.connect(lambda: self.show_properties(item_path))
        menu.rename_action.triggered.connect(lambda: self.rename_item(item_path))
        menu.delete_action.triggered.connect(self.delete_selected_items)
        menu.copy_action.triggered.connect(lambda: self.copy_item(item_path))
        menu.cut_action.triggered.connect(lambda: self.cut_item(item_path))
        menu.paste_action.setEnabled(bool(self.clipboard_paths))

        #It must always be in the last position.
        menu.exec(self.viewport().mapToGlobal(position))

    #Add propeties menu.
    def show_properties(self, item_path):
        try:
            file_info = item_path.stat()

            item_type = "Cartella" if item_path.is_dir() else "File"

            size = file_info.st_size

            modified = datetime.fromtimestamp(file_info.st_mtime).strftime("%d/%m/%Y %H:%M:%S")

            information = (
                f"Nome: {item_path.name}\n"
                f"Tipo: {item_type}\n"
                f"Percorso: {item_path}\n"
                f"Dimensione: {size:,} byte\n"
                f"Ultima modifica: {modified}"
            )

            QMessageBox.information(
                self,
                "Proprietà",
                information
            )

        except OSError as error:
            QMessageBox.warning(
                self,
                "Errore",
                f"Impossibile leggere le proprietà:\n{error}"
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
    #Add delete/Sigle deletion
    def delete_item(self, item_path):
            confirmation = QMessageBox.question(
                self,
                "Confirm deletion",
                f'Do you want to permanently delete "{item_path.name}"?',
                QMessageBox.StandardButton.Yes | 
                QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            
            if confirmation !=QMessageBox.StandardButton.Yes:
                return
            try:
                if item_path.is_dir():
                    item_path.rmdir()
                else:
                    item_path.unlink()
                self.load_directory(item_path.parent, add_history=False)
            except OSError as error:
                QMessageBox.warning(self, "Error", f"'Unable to delete the item:/n{error}'" )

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
                if item_path.is_dir() and not item_path.is_symlink():
                    shutil.rmtree(item_path)
                else:
                    item_path.unlink()

            except OSError as error:
                errors.append(f"{item_path.name}: {error}")

        self.load_directory(self.current_path, add_history=False)

        if errors:
            QMessageBox.warning(
                self,
                "Deletion errors",
                "\n".join(errors)
            )


        self.load_directory(self.current_path, add_history=False)

        if errors:
            QMessageBox.warning(
                self,
                "Deletion errors",
                "\n".join(errors)
            )

    #Add copy and cut
    def copy_item(self, item_path):
        self.clipboard_paths=[ Path(item.data(Qt.ItemDataRole.UserRole)
        for item in self.selectedItems())
        ]

        self.clipboard_operation ="copy"

    def cut_item(self,item_path):
        self.clipboard_paths=[ Path(item.data(Qt.ItemDataRole.UserRole)
                for item in self.selectedItems())
                ]
        
        self.clipboard_operation ="cut"
            
    #Add previsor paste
    def paste_item(self):

        if self.clipboard_path is None:
            return

        try:
            for source in self.clipboard_paths:

                destination= self.current_path / source.name

                if destination.exists():
                    QMessageBox.warning(
                        self,
                        "Error", f"An element named '{source.name}' already exists."
                    )
                    continue
                if self.clipboard_operation == "copy":
                    if source.is_dir():
                        shutil.copytree(source, destination)
                    else:
                        shutil.copy2(source, destination)
                elif self.clipboard_operation=="cut":
                    source.rename(destination)

                if self.clipboard_operation == "cut":
                    self.clipboard_paths.clear()
                    self.clipboard_operation = None

                self.load_directory(self.current_path, add_history=False)
        except OSError as error:
            QMessageBox.warning(
            self,
            "Error",
            f"Unable to complete the operation:\n{error}"
        )

    
    #Add Button Back.
    def go_back(self):
        if self.history_index > 0:
            self.history_index -= 1

        previous_path = self.history[self.history_index]
        self.load_directory(previous_path, add_history=False)


    #Add Button Forward.
    def go_forward(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1

        next_path = self.history[self.history_index]
        self.load_directory(next_path, add_history=False)


    #Add Button Home.
    def go_home(self):
        
        self.load_directory(Path.home())