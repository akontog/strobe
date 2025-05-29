import json

class ParticipantShape:
    pass

class ParticipantPoint:
    def __init__(self, id, name, x, y):
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.highlighted = False

class Participant (ParticipantPoint):
    def __init__(self, x, y, id=-1, name='unnamed', w=40, h=40):
        super().__init__(id, name, x, y)
        self.w = w
        self.h = h
    def is_in(self, pos):
        print("is in:", pos, self.x, self.y, self.w, self.h)
        is_in_X_axis = pos.x() > self.x - self.w /2 and pos.x() < self.x + self.w / 2
        is_in_Y_axis = pos.y() > self.y - self.h / 2 and pos.y() < self.y + self.h / 2
        print(is_in_X_axis and is_in_Y_axis)
        return is_in_X_axis and is_in_Y_axis
    
class Triangle(ParticipantShape):
    def __init__(self, p1, p2, p3):
        self.p1 = p1
        self.p2 = p2
        self.p3 = p3

class Line(ParticipantShape):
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
        elif isinstance(obj, ParticipantPoint):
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