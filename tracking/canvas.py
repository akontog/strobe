from PyQt6.QtWidgets import QLabel
from PyQt6.QtGui import QPainter, QColor, QPen, QCursor,QIcon
from PyQt6.QtCore import Qt, QPoint, QRect

from info import Participant
from namedialog import TextInputDialog


class MyWidget(QLabel):
    def __init__(self, mainwindow, particp_dict={}):
        super().__init__()
        self.mainwindow = mainwindow
        self.particp_dict = particp_dict
        self.setMouseTracking(True)
        self.selected_participant = None
    
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position().toPoint()  # Qt6 uses event.position()
            print(f"Mouse pressed at: {pos.x()}, {pos.y()}")
            print(f"{self.mainwindow.settings['edit_mode']=}")
   
            if (self.mainwindow.settings['edit_mode']=='participant'):
                for part in list(self.particp_dict.values()):
                    if part.is_in(pos):
                        dialog = TextInputDialog()
                        if dialog.exec():  # .exec() shows the modal dialog
                            part.name = dialog.get_text()
                        part.highlighted = False # Not good but working...

            self.update()  # Trigger repaint if needed        

class CameraWidget(MyWidget):
    def __init__(self, mainwindow,particp_dict={}):
        super().__init__(mainwindow,particp_dict)
    
        
    # def eventFilter(self, source, event):
    #     print(event)
    #     return super().eventFilter(source, event)

    def mouseMoveEvent(self, event):
        #pos = event.position().toPoint()  # Qt6 uses event.position()
        pos = event.pos()
#        print("move event:" + str(pos.x()), str(pos.y()))
        if (self.mainwindow.settings['edit_mode']=='participant'):
            for part in list(self.particp_dict.values()):
                if part.is_in(pos):
                    part.highlighted = True
                else: 
                    part.highlighted = False
        
    def mouseReleaseEvent(self, event):
        pass


class CanvasWidget(MyWidget):
    def __init__(self, mainwindow, particp_dict={}):
        super().__init__(mainwindow, particp_dict)
        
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
        print('self.mainwindow.edit_mode:',self.mainwindow.settings['edit_mode'])
        if (self.mainwindow.settings['edit_mode']=='participant'):
            for part in list(self.particp_dict.values()):
                print(pos,part.x,part.y)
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
