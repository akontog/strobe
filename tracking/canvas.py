
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtCore import Qt, QPoint, QRect

from info import Participant

class CanvasWidget(QWidget):
    def __init__(self, particp_dict={}):
        super().__init__()
        self.particp_dict = particp_dict
        self.setMouseTracking(True)
        self.selected_participant = None
        self.drag_offset = QPoint()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(240, 240, 240))  # Light gray

        for part in self.particp_dict.values():
            painter.setBrush(QColor(100, 200, 250, 180))
            painter.setPen(QPen(Qt.GlobalColor.blue, 2))
            painter.drawRect(int(part.x), int(part.y), int(part.w), int(part.h))
            painter.drawText(int(part.x) + 5, int(part.y) + 15, part.name)
    def mousePressEvent(self, event):
        pos = event.pos()
        for pid, part in self.particp_dict.items():
            rect = QRect(int(part.x), int(part.y), int(part.w), int(part.h))
            if rect.contains(pos):
                self.selected_participant = pid
                self.drag_offset = QPoint(pos.x() - int(part.x), pos.y() - int(part.y))
                break
        else:
            # Create new participant
            new_id = f"manual_{len(self.particp_dict)}"

            self.particp_dict[new_id] = Participant(pos.x(), pos.y())
            self.update()

    def mouseMoveEvent(self, event):
        if self.selected_participant:
            pos = event.pos()
            part = self.particp_dict[self.selected_participant]
            part.x = pos.x() - self.drag_offset.x()
            part.y = pos.y() - self.drag_offset.y()
            self.update()

    def mouseReleaseEvent(self, event):
        self.selected_participant = None
