import sys
import json

import websockets
from qasync import QEventLoop, asyncSlot
import asyncio

from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit
from PyQt6.QtGui import QPainter, QColor
from PyQt6.QtCore import Qt, QPoint



class ClientCanvas(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(600, 400)
        self.client_name = ""
        self.clients = {}
        self.drag = False
        self.pos = QPoint(200, 200)
        self.connected = False
        self.websocket = None

    def paintEvent(self, event):
        painter = QPainter(self)
        for name, p in self.clients.items():
            color = QColor("blue") if name == self.client_name else QColor("black")
            painter.setBrush(color)
            painter.drawEllipse(p["x"] - 5, p["y"] - 5, 20, 20)
            painter.drawText(p["x"] - 20, p["y"] + 25, name)

    def mousePressEvent(self, event):
        if abs(event.position().x() - self.pos.x()) < 20 and abs(event.position().y() - self.pos.y()) < 20:
            self.drag = True

    def mouseMoveEvent(self, event):
        if self.drag:
            self.pos = QPoint(int(event.position().x()), int(event.position().y()))
            self.clients[self.client_name] = {"x": self.pos.x(), "y": self.pos.y()}
            self.update()
            if self.connected:
                self.send_position()

    def mouseReleaseEvent(self, event):
        self.drag = False

    async def connect(self, name):
        self.client_name = name
        self.websocket = await websockets.connect("ws://localhost:8765")
        self.connected = True
        client_info = {"name": self.client_name, "position": {"x": self.pos.x(), "y": self.pos.y()}}
        print("Sending " + str(client_info))
        await self.websocket.send(json.dumps({
            "id": 1,
            "operant": client_info
        }))
        asyncio.create_task(self.listen())

    async def listen(self):
        try:
            async for message in self.websocket:
                print(message)
                self.clients = json.loads(message)
                
                print(f"Painting {len(self.clients)} clients...")
                self.update()
        except websockets.ConnectionClosed:
            print("Connection closed.")

    def send_position(self):
        if self.websocket:
            client_info = {"name": self.client_name, "position": {"x": self.pos.x(), "y": self.pos.y()}}
            asyncio.create_task(self.websocket.send(json.dumps({
                "id": 2,
                "operant": client_info
            })))

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.canvas = ClientCanvas()
        self.input = QLineEdit()
        self.button = QPushButton("Connect")

        layout = QVBoxLayout(self)
        layout.addWidget(self.input)
        layout.addWidget(self.button)
        layout.addWidget(self.canvas)

        self.button.clicked.connect(self.handle_connect)

    @asyncSlot()
    async def handle_connect(self):
        name = self.input.text()
        await self.canvas.connect(name)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    window = MainWindow()
    window.show()

    with loop:
        loop.run_forever()
