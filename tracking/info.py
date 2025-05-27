import json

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
    nextid = 0
    def __init__(self, x, y, id=-1, name='unnamed', w=100, h=80):
        super().__init__(id, name, x, y)
        self.w = w
        self.h = h
    #def __init__(self, x, y, w=100, h=80):
    #    super().__init__(nextid, str(nextid), x, y)
    #    nextid+=1
class Triangle(Shape):
    def __init__(self, p1, p2, p3):
        self.p1 = p1
        self.p2 = p2
        self.p3 = p3

class Line(Shape):
    def __init__(self, a, b):
        pass

class CustomEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Participant):
            return {
                'type': obj.__class__.__name__,
                'id': obj.id,
                'name': obj.name,
                'x': obj.x,
                'y': obj.y,
                'w': obj.w,
                'h': obj.h,
            }
        elif isinstance(obj, Point):
            return {
                'type': obj.__class__.__name__,
                'id': obj.id,
                'name': obj.name,
                'x': obj.x,
                'y': obj.y,
            }
        elif isinstance(obj, Triangle):
            return {
                'type': 'Triangle',
                'p1': self.default(obj.p1),
                'p2': self.default(obj.p2),
                'p3': self.default(obj.p3)
            }
        return super().default(obj)