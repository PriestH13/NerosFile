
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import QDialog,QVBoxLayout,QFormLayout,QLabel,QDialogButtonBox
from PySide6.QtCore import Qt


class PropertiesDialog(QDialog):

    def __init__(self, item_path, parent=None):
        super().__init__(parent)

        self.item_path = Path(item_path)

        self.setWindowTitle("Properties")
        self.setMinimumWidth(450)

        self.setup_ui()
        self.load_properties()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        self.name_label = QLabel()
        self.type_label = QLabel()
        self.path_label = QLabel()
        self.size_label = QLabel()
        self.modified_label = QLabel()
        self.accessed_label = QLabel()

        self.path_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        form_layout.addRow("Name:", self.name_label)
        form_layout.addRow("Type:", self.type_label)
        form_layout.addRow("Location:", self.path_label)
        form_layout.addRow("Size:", self.size_label)
        form_layout.addRow("Modified:", self.modified_label)
        form_layout.addRow("Last accessed:", self.accessed_label)

        main_layout.addLayout(form_layout)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )

        buttons.rejected.connect(self.reject)

        main_layout.addWidget(buttons)

    def load_properties(self):

        file_info = self.item_path.stat()

        item_type = "Folder" if self.item_path.is_dir() else "File"

        size = file_info.st_size

        units = ["B", "KB", "MB", "GB", "TB"]
        unit_index = 0

        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1

        formatted_size = f"{size:.2f} {units[unit_index]}"

        modified = datetime.fromtimestamp(
            file_info.st_mtime
        ).strftime("%d/%m/%Y %H:%M:%S")

        accessed = datetime.fromtimestamp(
            file_info.st_atime
        ).strftime("%d/%m/%Y %H:%M:%S")

        self.name_label.setText(self.item_path.name)
        self.type_label.setText(item_type)
        self.path_label.setText(str(self.item_path))
        self.size_label.setText(formatted_size)
        self.modified_label.setText(modified)
        self.accessed_label.setText(accessed)
