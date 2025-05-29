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