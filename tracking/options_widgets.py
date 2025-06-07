from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
    QPushButton, QComboBox, QFormLayout, QLabel, QLineEdit, QInputDialog
)
from PyQt6.QtCore import Qt

class ParticipantsWidget(QWidget):
    """
    Widget for showing participants info.

    Parameters:
        mainwindow(MainWindow): the main window of the app
    """
    def __init__(self,mainwindow):
        super().__init__()
        self.mainwindow = mainwindow
        

        main_layout = QHBoxLayout()  # κύρια διάταξη

        # -------- left column --------
        left_layout = QVBoxLayout()
        self.list_widget = QListWidget()
        left_layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Προσθήκη")
        del_btn = QPushButton("Διαγραφή")
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(del_btn)
        left_layout.addLayout(btn_layout)

        main_layout.addLayout(left_layout)

        # -------- right column --------
        right_layout = QVBoxLayout()

        self.combo = QComboBox()
        self.combo.currentIndexChanged.connect(self.update_fields)
        right_layout.addWidget(self.combo)

        self.id_field = QLineEdit()
        self.id_field.setReadOnly(True)

        # Δίπλα δίπλα X και Y
        pos_layout = QHBoxLayout()
        self.x_field = QLineEdit()
        self.y_field = QLineEdit()
        self.x_field.setReadOnly(True)
        self.y_field.setReadOnly(True)
        pos_layout.addWidget(QLabel("X:"))
        pos_layout.addWidget(self.x_field)
        pos_layout.addWidget(QLabel("Y:"))
        pos_layout.addWidget(self.y_field)
        right_layout.addLayout(pos_layout)

        # Δίπλα δίπλα width και height
        size_layout = QHBoxLayout()
        self.w_field = QLineEdit()
        self.h_field = QLineEdit()
        self.w_field.setReadOnly(True)
        self.h_field.setReadOnly(True)
        size_layout.addWidget(QLabel("Πλάτος:"))
        size_layout.addWidget(self.w_field)
        size_layout.addWidget(QLabel("Ύψος:"))
        size_layout.addWidget(self.h_field)
        right_layout.addLayout(size_layout)

        # Πεδίο ονόματος
        self.name_field = QLineEdit()
        self.name_field.editingFinished.connect(self.rename_participant)
        form_layout = QFormLayout()
        form_layout.addRow("ID:", self.id_field)
        form_layout.addRow("Όνομα:", self.name_field)
        right_layout.addLayout(form_layout)

        main_layout.addLayout(right_layout)
        self.setLayout(main_layout)

        # Σύνδεση κουμπιών
        add_btn.clicked.connect(self.add_participant)
        del_btn.clicked.connect(self.remove_selected)

        self.refresh(True)

    def refresh(self, full=False):
        if full:
            self.list_widget.clear()
            self.combo.clear()
            for part in self.mainwindow.tracking.particp_dict.values():
                self.list_widget.addItem(part.name)
                self.combo.addItem(part.name, userData=part.id)
        self.update_fields(self.combo.currentData(),full)
    
    def add_participant(self):
        name, ok = QInputDialog.getText(self, "Νέος συμμετέχων", "Όνομα:")
        if ok and name:
            new_id = max((p["id"] for p in self.participants), default=0) + 1
            self.participants.append({"name": name, "id": new_id, "x": 0, "y": 0, "width": 50, "height": 50})
            self.refresh()

    def remove_selected(self):
        index = self.list_widget.currentRow()
        if 0 <= index < len(self.participants):
            del self.participants[index]
            self.refresh()

    def update_fields(self, id, full=False):
        
        if id and id!=-1:
            p = self.mainwindow.tracking.particp_dict[id]
            if full:
                self.name_field.setText(p.name)
                self.id_field.setText(str(p.id))
            self.x_field.setText(str(p.getX()))
            self.y_field.setText(str(p.getY()))
            self.w_field.setText(str(p.w))
            self.h_field.setText(str(p.h))
            
        else:
            self.id_field.clear()
            self.x_field.clear()
            self.y_field.clear()
            self.w_field.clear()
            self.h_field.clear()
            self.name_field.clear()

    def rename_participant(self):
        pass
