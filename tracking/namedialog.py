from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QLineEdit, QPushButton, QMessageBox, QDialogButtonBox
)
import sys

class TextInputDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(self.tr("Participants info"))
        self.setModal(True)  # Makes it modal
        self.setFixedSize(300, 120)

        # Layout and widgets
        layout = QVBoxLayout(self)
        self.text_field = QLineEdit(self)
        self.text_field.setPlaceholderText(self.tr("Give your name"))

        # Dialog buttons (OK / Cancel)
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self
        )

        layout.addWidget(self.text_field)
        layout.addWidget(self.button_box)

        # Connect buttons
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

    def get_text(self):
        return self.text_field.text()


# Example usage
if __name__ == "__main__":
    app = QApplication(sys.argv)

    dialog = TextInputDialog()
    if dialog.exec():  # .exec() shows the modal dialog
        name_text = dialog.get_text()
        QMessageBox.information(None, "You Entered", name_text)
    else:
        QMessageBox.information(None, "Canceled", "No text entered.")

    sys.exit()
