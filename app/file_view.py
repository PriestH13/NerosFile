from PySide6.QtWidgets import QListWidget, QListWidgetItem ,QMessageBox
from PySide6.QtCore import QSize, Qt , Signal, QUrl
from PySide6.QtGui import QIcon, QDesktopServices
from pathlib import Path


class FileView(QListWidget):

    navigation_changed = Signal(bool,bool)
    path_changed = Signal(str)

    FILE_ICONS = {

        # Documents
        ".pdf": "application-pdf",
        ".doc": "x-office-document",
        ".docx": "x-office-document",
        ".odt": "x-office-document",
        ".rtf": "x-office-document",
        ".txt": "text-x-generic",
        ".md": "text-markdown",

        # Spreadsheets
        ".xls": "x-office-spreadsheet",
        ".xlsx": "x-office-spreadsheet",
        ".ods": "x-office-spreadsheet",
        ".csv": "x-office-spreadsheet",

        # Presentations
        ".ppt": "x-office-presentation",
        ".pptx": "x-office-presentation",
        ".odp": "x-office-presentation",

        # Images
        ".png": "image-x-generic",
        ".jpg": "image-x-generic",
        ".jpeg": "image-x-generic",
        ".gif": "image-x-generic",
        ".webp": "image-x-generic",
        ".bmp": "image-x-generic",
        ".svg": "image-x-generic",
        ".tiff": "image-x-generic",
        ".ico": "image-x-generic",
        ".heic": "image-x-generic",
        ".raw": "image-x-generic",

        # Videos
        ".mp4": "video-x-generic",
        ".mkv": "video-x-generic",
        ".avi": "video-x-generic",
        ".mov": "video-x-generic",
        ".webm": "video-x-generic",
        ".wmv": "video-x-generic",
        ".flv": "video-x-generic",
        ".mpeg": "video-x-generic",

        # Audio
        ".mp3": "audio-x-generic",
        ".wav": "audio-x-generic",
        ".flac": "audio-x-generic",
        ".ogg": "audio-x-generic",
        ".aac": "audio-x-generic",
        ".m4a": "audio-x-generic",
        ".wma": "audio-x-generic",

        # Archives
        ".zip": "package-x-generic",
        ".rar": "package-x-generic",
        ".7z": "package-x-generic",
        ".tar": "package-x-generic",
        ".gz": "package-x-generic",
        ".bz2": "package-x-generic",
        ".xz": "package-x-generic",
        ".iso": "media-optical",

        # Programming
        ".py": "text-x-python",
        ".pyw": "text-x-python",
        ".js": "text-x-script",
        ".ts": "text-x-script",
        ".html": "text-html",
        ".css": "text-css",
        ".json": "application-json",
        ".xml": "text-xml",
        ".sql": "text-x-script",
        ".sh": "text-x-script",
        ".c": "text-x-csrc",
        ".cpp": "text-x-c++src",
        ".h": "text-x-chdr",
        ".java": "text-x-java",
        ".dart": "text-x-script",

        # Other
        ".exe": "application-x-executable",
        ".deb": "application-x-deb",
        ".rpm": "application-x-rpm",
        ".apk": "application-x-executable",
        ".ttf": "font-x-generic",
        ".otf": "font-x-generic",
        ".log": "text-x-log",
    }
    def get_file_icon(self, file_path):
        extension = file_path.suffix.lower()
        icon_name = self.FILE_ICONS.get(extension, "unknown")

        print(f"File: {file_path.name} | Icon: {icon_name}")

        icon = QIcon.fromTheme(icon_name)

        return icon

    def __init__(self):
        super().__init__()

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
        self.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.itemDoubleClicked.connect(self.open_folder)
        self.load_directory(Path.home())

    #Read directory.
    def load_directory(self, path, add_history=True):
        path = Path(path)
        if not path.is_dir():
            QMessageBox.warning(self, "Error", "The specified directory does not exist or is not a folder.")
            return
        try:
            folders=sorted(path.iterdir(), key=lambda p: p.name.lower())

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
        for folder in sorted(path.iterdir(), key=lambda p: p.name.lower()):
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
    #Open folder.
    def open_folder(self, item):
        item_path = Path(item.data(Qt.ItemDataRole.UserRole))
        if item_path.is_dir():
            self.load_directory(item_path)
        elif item_path.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(item_path)))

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