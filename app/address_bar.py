from PySide6.QtWidgets import QLineEdit

class AddressBar(QLineEdit):
    def __init__(self):
        super().__init__()

        self.setPlaceholderText("Enter a path...")
        self.clearButtonEnabled = True

    def update_path(self, path):
        self.setText(str(path))