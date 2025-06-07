import json
from PyQt6.QtGui import QPainter
from PyQt6.QtCore import QPoint
from PyQt6.QtGui import QPen, QColor,QFontMetrics
from PyQt6.QtCore import  Qt
class ParticipantShape:
    def __init__(self, color="black", width=2):
        self.color = color
        self.width = width

# have , name, color and size and can be selected (or not)
class Participant:
    """
    All kind of participants:
    1. embodied
    2. virtual
    3. remote
    Attributes:
        x (int): (x,y) of participant
        y (int): (x,y) of participant
        name (str):
        color (str):
        size (int):
    """
    def __init__(self, x, y, name, color, size=10):
        self.name = name
        self.pos = (x,y)
        self.selected = False
        self.color = color
        self.size = size
    # is pos near (x,y)
    def is_in(self, pos):
        """
        Is pos (mouse pressed) in this participant
        
        Parameters:
        pos (PyQt6.QtCore.QPoint): position mouse is pressed.
        """
        is_in_X_axis = pos.x() > self.getX() - 20 and pos.x() < self.getX() + 20
        is_in_Y_axis = pos.y() > self.getY() - 20 and pos.y() < self.getY() + 20
        print("is_in:",self.name,(is_in_X_axis and is_in_Y_axis))
        return is_in_X_axis and is_in_Y_axis
    def getX(self):
        return self.pos[0]
    def getY(self):
        return self.pos[1]
    def draw(self,painter,visible_rects):
        """
        Draws participant.

        Parameters:
        painter (PyQt6.QtGui.QPainter): Used for painting in PyQt
        visible_rects (bool): if a rectangle round the participant is visible

        """
        if visible_rects:
            color = QColor("yellow")
            color.setAlpha(30)
            painter.setBrush(color)
            # if selected, make it darker and less transparent
            if self.selected:
                color = color.darker(120)
                color.setAlpha(80)
            painter.drawRect(int(self.getX()-self.w/2), int(self.getY()-self.h/2), self.w, self.h)

        painter.setPen(Qt.GlobalColor.blue)
        font = painter.font()
        text_id = self.name #"ID" + str(track_id)
        metrics = QFontMetrics(font)
        id_text_width = metrics.horizontalAdvance(text_id)
        id_text_height = metrics.height()


        painter.drawText(int(self.getX() -  id_text_width // 2), int(self.getY() + id_text_height + 3), text_id)
        color = QColor(self.color)
        painter.setBrush(color)
        painter.drawEllipse(int(self.getX() - self.size/2), int(self.getY() - self.size/2), self.size, self.size)
class EmbodiedParticipant (Participant):
    def __init__(self, x, y,w,h,id, name,color="black",size=10):
        super().__init__(x, y,name,color,size)
        self.id = id
        self.w = w
        self.h = h
    # Updates position of the participants rectangle
    def update(self,x,y,w,h):
        self.pos =(x,y)
        self.w = w
        self.h = h
    def __str__(self):
        idstr = "id:"+str(self.id)
        posstr = "("+str(self.getX())+","+str(self.getY())+")"
        sizestr = "width:"+str(self.w)+" height:"+str(self.h)
        return idstr+posstr+sizestr
class VirtualParticipant(Participant):
    def __init__(self, x, y,name='unnamed',id=None,color="blue", size=4):
        super().__init__( x, y,name,color,size)
        self.id = id
    
class Triangle(ParticipantShape):
    def __init__(self, p1, p2, p3):
        self.p1 = p1
        self.p2 = p2
        self.p3 = p3


class Line(ParticipantShape):
    def __init__(self, p1, p2, color="black", width=2):
        super().__init__(color, width)
        self.points = [p1, p2]
class Polygon(ParticipantShape):
    def __init__(self, points, color="black", width=2):
        super().__init__(color, width)
        self.points = points


class Activity:
    def __init__(self, shapes):
        self.shapes = shapes
    def draw_shapes(self, painter: QPainter):
        for shape in self.shapes:
            pen = QPen()
            pen.setColor(QColor(shape.color))
            pen.setWidth(shape.width)
            painter.setPen(pen)

            if isinstance(shape, VirtualParticipant):
                painter.drawEllipse(QPoint(shape.x, shape.y), shape.width, shape.width)

            elif isinstance(shape, Line):
                p1, p2 = shape.points
                painter.drawLine(QPoint(p1.x, p1.y), QPoint(p2.x, p2.y))

            elif isinstance(shape, Polygon):
                qpoints = [QPoint(p.x, p.y) for p in shape.points]
                for i in range(len(qpoints)):
                    painter.drawLine(qpoints[i], qpoints[(i + 1) % len(qpoints)])
class CustomEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Participant):
            return {
                'type': obj.__class__.__name__,
                'id': obj.id,
                'name': obj.name,
                'x': obj.getX(),
                'y': obj.getY(),
                'w': obj.w,
                'h': obj.h,
            }
        #elif isinstance(obj, ParticipantPoint):
        #    return {
        #        'type': obj.__class__.__name__,
        #        'id': obj.id,
        #        'name': obj.name,
        #        'x': obj.x,
        #        'y': obj.y,
        #    }
        elif isinstance(obj, Triangle):
            return {
                'type': 'Triangle',
                'p1': self.default(obj.p1),
                'p2': self.default(obj.p2),
                'p3': self.default(obj.p3)
            }
        return super().default(obj)