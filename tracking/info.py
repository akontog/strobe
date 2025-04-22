
class Shape:
    pass

class Point:
    def __init__(self, id, name, x, y):
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.highlighted = False

class Participant (Point):
    def __init__(self, id, name, x, y, w, h):
        super().__init__(id, name, x, y)
        self.w = w
        self.h = h



class Segment(Shape):
    segments = {}
    def __init__(self, id1, id2):
        Segment.segments[id1]=id1

    def add_segment(id1, id2):
        Segment.segments[id1]=id1
    
    def get_segments():
        return Segment.segments
    
class Triangle(Shape):
    def __init__(self, p1, p2, p3):
        self.p1 = p1
        self.p2 = p2
        self.p3 = p3

class Line(Shape):
    def __init__(self, a, b):
        pass
