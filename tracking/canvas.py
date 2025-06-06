from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtCore import Qt, QPoint, QRect

from participants import Participant
from namedialog import TextInputDialog


class MyWidget(QLabel):
    def __init__(self, mainwindow):
        super().__init__()
        self.mainwindow = mainwindow
        self.setMouseTracking(True)
        self.selected_participant = None
    def mousePressEvent(self, event):
        pos = event.pos()
        print(f"Mouse pressed at: {pos.x()}, {pos.y()}")
        
#        print("move event:" + str(pos.x()), str(pos.y()))
        if (self.mainwindow.settings['edit_mode']=='participant'):
            print("participants:",len(self.mainwindow.tracking.particp_dict.values()))
            for part in list(self.mainwindow.tracking.particp_dict.values()):
                print(part)
                if part.is_in(pos):
                    part.highlighted = True
                else: 
                    part.highlighted = False  
    def mouseReleaseEvent(self, event):
        pass
class CameraWidget(MyWidget):
    def __init__(self, mainwindow):
        super().__init__(mainwindow)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(400, 300)
    # def eventFilter(self, source, event):
    #     print(event)
    #     return super().eventFilter(source, event)

    
        
    
    def resizeEvent(self, event):
        pix = self.pixmap()
        if pix:
            scaled = pix.scaled(
                self.size(), 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )
            super().setPixmap(scaled)

class CanvasWidget(MyWidget):
    def __init__(self, mainwindow):
        super().__init__(mainwindow)
        
        self.drag_offset = QPoint()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(240, 240, 240))  # Light gray

        for part in list(self.particp_dict.values()):
            painter.setBrush(QColor(100, 200, 250, 180))
            painter.setPen(QPen(Qt.GlobalColor.blue, 2))
            painter.drawRect(int(part.x), int(part.y), int(part.w), int(part.h))
            painter.drawText(int(part.x) + 5, int(part.y) + 15, part.name)


    def mousePressEvent(self, event):
        pos = event.pos()
        #print('self.mainwindow.edit_mode:',self.mainwindow.settings['edit_mode'])
        if (self.mainwindow.settings['edit_mode']=='participant'):
            for part in list(self.particp_dict.values()):
                if part.is_in(pos):
                    dialog = TextInputDialog()
                    if dialog.exec():  # .exec() shows the modal dialog
                        part.name = dialog.get_text()
                    part.highlighted = False # Not good but working...
        else:
            for pid, part in self.particp_dict.items():
                rect = QRect(int(part.x), int(part.y), int(part.w), int(part.h))
                if rect.contains(pos):
                    self.selected_participant = pid
                    self.drag_offset = QPoint(pos.x() - int(part.x), pos.y() - int(part.y))
                    break
            else:
                # Create new participant
                new_id = f"manual_{len(self.particp_dict)}"

                self.particp_dict[new_id] = Participant(pos.x()-20, pos.y()-20)
        self.update()

    def mouseMoveEvent(self, event):
        pos = event.pos()
        if self.mainwindow.settings['edit_mode']=='participant':
            #print("change name move")
            for part in list(self.particp_dict.values()):
                if part.is_in(pos):
                    part.highlighted = True
                else: 
                    part.highlighted = False
        elif self.selected_participant:
            part = self.particp_dict[self.selected_participant]
            part.x = pos.x() - self.drag_offset.x()
            part.y = pos.y() - self.drag_offset.y()
            self.update()

    def mouseReleaseEvent(self, event):
        self.selected_participant = None