from PyQt6.QtGui import QPainter
from PyQt6.QtCore import QPoint
from PyQt6.QtGui import QPen, QColor
class Shape:
    def __init__(self, color="black", width=2):
        self.color = color
        self.width = width
class Point(Shape):
    def __init__(self, x, y,id=None,color="black", width=4):
        super().__init__(color, width)
        self.id = id
        self.x = x
        self.y = y
    
class Line(Shape):
    def __init__(self, p1, p2, color="black", width=2):
        super().__init__(color, width)
        self.points = [p1, p2]
class Polygon(Shape):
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

            if isinstance(shape, Point):
                painter.drawEllipse(QPoint(shape.x, shape.y), shape.width, shape.width)

            elif isinstance(shape, Line):
                p1, p2 = shape.points
                painter.drawLine(QPoint(p1.x, p1.y), QPoint(p2.x, p2.y))

            elif isinstance(shape, Polygon):
                qpoints = [QPoint(p.x, p.y) for p in shape.points]
                for i in range(len(qpoints)):
                    painter.drawLine(qpoints[i], qpoints[(i + 1) % len(qpoints)])