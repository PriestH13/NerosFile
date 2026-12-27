from PySide6.QtWidgets import QToolBar, QComboBox, QPushButton
from PySide6.QtCore import Signal, Qt


class ToolBar(QToolBar):

    sort_changed = Signal(str)
    sort_order_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMovable(False)

        # Sorting options
        self.sort_combo = QComboBox()

        self.sort_combo.addItem("Name", "name")
        self.sort_combo.addItem("Size", "size")
        self.sort_combo.addItem("Date modified", "date")
        self.sort_combo.addItem("File type", "type")

        self.sort_combo.currentIndexChanged.connect(
            self.emit_sort_changed
        )

        self.addWidget(self.sort_combo)

        self.sort_button = QPushButton("Ascending ↑")
        self.sort_button.setCheckable(True)

        self.sort_button.toggled.connect(
            self.change_sort_order
        )

        self.addWidget(self.sort_button)

    def emit_sort_changed(self, index):

        sort_by = self.sort_combo.currentData()
        self.sort_changed.emit(sort_by)

    def change_sort_order(self, checked):

        if checked:
            self.sort_button.setText("Descending ↓")
        else:
            self.sort_button.setText("Ascending ↑")

        self.sort_order_changed.emit(checked)