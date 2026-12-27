from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLineEdit

class AddressBar(QLineEdit):

    path_submitted = Signal(str)

    def __init__(self):
        super().__init__()

        self.setPlaceholderText("Enter a path...")
        self.setClearButtonEnabled(True)

        self.returnPressed.connect(self.submit_path)

    def update_path(self, path):
        self.setText(str(path))

    def submit_path(self):
        path = self.text().strip()

        if path:
            self.path_submitted.emit(path)
