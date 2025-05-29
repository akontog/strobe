from PyQt6.QtGui import QPainter
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QPen
class Shape:
    pass
class Point(Shape):
    def __init__(self, x, y):
        self.x = x
        self.y = y
class Line(Shape):
    def __init__(self, p1, p2):
        self.points =[p1,p2]
class Polygon(Shape):
    def __init__(self, points):
        self.points = points
class Activity:
    def __init__(self, shapes):
        self.shapes = shapes
    def draw_shapes(self,painter: QPainter):
        pen = QPen(Qt.GlobalColor.black)
        pen.setWidth(2)
        painter.setPen(pen)

        for shape in self.shapes:
            if isinstance(shape, Point):
                painter.drawEllipse(QPoint(shape.x, shape.y), 4, 4)

            elif isinstance(shape, Line):
                p1, p2 = shape.points
                painter.drawLine(QPoint(p1.x, p1.y), QPoint(p2.x, p2.y))

            elif isinstance(shape, Polygon):
                qpoints = [QPoint(p.x, p.y) for p in shape.points]
                for i in range(len(qpoints)):
                    painter.drawLine(qpoints[i], qpoints[(i + 1) % len(qpoints)])