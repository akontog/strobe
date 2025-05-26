import sys
import cv2
import asyncio
# import threading
import websockets
import json
import itertools
import logging
from datetime import datetime
from collections import deque
import numpy as np

from PyQt6.QtGui import QAction,QIcon;
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, 
    QVBoxLayout, QFileDialog, QMessageBox, QToolBar)
from PyQt6.QtGui import QPixmap, QImage, QPainter, QPen, QFontMetrics, QColor
from PyQt6.QtCore import QTimer, Qt, QEvent, QPoint

# from qasync import QEventLoop, asyncSlot
# object detection
from ultralytics import YOLO
# object tracking
from deep_sort_realtime.deepsort_tracker import DeepSort

from namedialog import TextInputDialog
from info import Participant, CustomEncoder
from centerkalman import CenterKalman


def get_center(x, y, w, h):
    return x + 0.5 * w, y + 0.5 * h

# Stores tracked participants by ID
particp_dict = {}
# client_name = ""
# clients = {}
# Network TODO
class NetUpdateEvent(QEvent):
    def __init__(self, text):
        super().__init__(QEvent.Type(QEvent.registerEventType()))
        self.text = text

# Main GUI Class
class VideoWindow(QMainWindow):
    def __init__(self, webcam=False):
        super().__init__()
        self.setMouseTracking(True)
        self.setWindowTitle("YOLO11 Object Detection with IDs - PyQt6")
       
        self.canvas_width = 640
        self.canvas_height = 480
        self.show_image = False
        self.change_name = False

        # Load YOLO model
        self.model = YOLO("yolo11n.pt")  # Update if "yolo11n.pt" exists

        # Initialize DeepSORT tracker
        self.tracker = DeepSort(max_iou_distance=0.8, max_age = 10, n_init=5)

        # Second kalman filter
        self.kalman = CenterKalman()

        # Moving average
        #self.history_dict = {} #deque(maxlen=5) # One queue per participant

        # Open webcam
        #if webcam:
        self.cap = cv2.VideoCapture(0)

        # Set up UI
        self.setup_ui()
        
        # Generate log filename with date and time
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        log_filename = f'log/snapshot_{timestamp}.log'

        # Configure logging
        logging.basicConfig(
            filename=log_filename,
            level=logging.INFO,
            format='%(asctime)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Timer for updating frames
        self.timer = QTimer()
        self.timer.timeout.connect(self.detect_and_display)
        self.timer.start(40)
       
    def setup_ui(self):
        # Video display label
        self.video_label = QLabel(self)
        self.video_label.setMouseTracking(True)
        self.video_label.setFixedSize(self.canvas_width, self.canvas_height)

    
        # Layouts
        
        self.main_layout = QVBoxLayout()
        self.main_layout.addWidget(self.video_label)
        
        central_widget = QWidget()
        central_widget.setLayout(self.main_layout)
        self.setCentralWidget(central_widget)

        self.init_tool_bar()
        self.init_menu_bar()
        #self.setLayout(main_layout)
    
    # Toolbar
    def init_tool_bar(self):
        toolbar = QToolBar("My main toolbar")
        toolbar.setStyleSheet("""
                QToolBar {
                    background-color: #f0f0f0;      /* Χρώμα φόντου */
                    spacing: 10px;                  /* Απόσταση μεταξύ κουμπιών */
                    padding: 5px;
                }
                QToolButton {
                    background-color: #e0e0e0;
                    border: none;
                    padding: 5px;
                }
                QToolButton:hover {
                    background-color: #d0d0d0;
                }
            """)
        self.video_button = QAction(QIcon("icons/video-off.svg"),"Εμφάνιση εικόνας", self)
        self.video_button.setToolTip("Εμφάνιση εικόνας")
        self.video_button.triggered.connect(self.toggle_show_image)
        toolbar.addAction(self.video_button)
        # Control button
        self.name_button = QAction(QIcon("icons/user-check.svg"),"Αλλαγή ονόματος", self)
        
        self.name_button.triggered.connect(self.change_client_name)
        toolbar.addAction(self.name_button)
        self.addToolBar(toolbar)
    # Main menu bar
    def init_menu_bar(self):
        menu_bar = self.menuBar()

        # ----- File Menu -----
        file_menu = menu_bar.addMenu("Αρχείο")

        open_action = QAction("Άνοιγμα", self)
        open_action.triggered.connect(self.open_file)

        exit_action = QAction("Έξοδος", self)
        exit_action.triggered.connect(self.close)

        file_menu.addAction(open_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        # ----- View Menu -----
        view_menu = menu_bar.addMenu("Προβολή")
        toggle_lines_action = QAction("Toggle Lines", self, checkable=True)
        toggle_lines_action.setChecked(True)
        toggle_lines_action.triggered.connect(self.toggle_lines)
        view_menu.addAction(toggle_lines_action)

        # ----- Help Menu -----
        help_menu = menu_bar.addMenu("Βοήθεια")
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    def open_file(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Open file', '.', "Video Files (*.mp4 *.avi)")
        if fname:
            print(f"Άνοιξες: {fname}")
            # Εδώ βάλε τον κώδικά σου για άνοιγμα βίντεο

    def toggle_lines(self, checked):
        print(f"Toggle lines: {'On' if checked else 'Off'}")
        # Εδώ βάλε έναν έλεγχο για το αν θα ζωγραφίζονται οι γραμμές μεταξύ ανθρώπων

    def show_about(self):
        QMessageBox.information(self, "About", "Αυτή είναι μια εφαρμογή ανίχνευσης συμμετεχόντων.\nandpapas © 2025")
    
    def change_client_name(self):
        self.change_name = True

    def toggle_show_image(self):
        self.show_image = not self.show_image
        if self.show_image:
            self.video_button.setToolTip("Απόκρυψη εικόνας")
            self.video_button.setText("Απόκρυψη εικόνας")
            self.video_button.setIcon(QIcon("icons/video-off.svg"))
        else:
            self.video_button.setToolTip("Εμφάνιση εικόνας")
            self.video_button.setText("Εμφάνιση εικόνας")
            self.video_button.setIcon(QIcon("icons/video.svg"))


    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position().toPoint()  # Qt6 uses event.position()
#            print(f"Mouse pressed at: {pos.x()}, {pos.y()}")
   
            if (self.change_name):
                for part in particp_dict.values():
                    if self.is_in(pos, part.x, part.y, part.w, part.h):
                        dialog = TextInputDialog()
                        if dialog.exec():  # .exec() shows the modal dialog
                            part.name = dialog.get_text()
                        part.highlighted = False # Not good but working...
                self.change_name = False

            self.update()  # Trigger repaint if needed

    # def eventFilter(self, source, event):
    #     print(event)
    #     return super().eventFilter(source, event)

    def mouseMoveEvent(self, event):
        pos = event.position().toPoint()  # Qt6 uses event.position()
#        print("move event:" + str(pos.x()), str(pos.y()))
        if (self.change_name):
            for part in particp_dict.values():
                if self.is_in(pos, part.x, part.y, part.w, part.h):
                    part.highlighted = True
                else: 
                    part.highlighted = False

    def is_in(self, pos, x, y, w, h):
        return pos.x() > x - w /2 and pos.x() < x + w / 2 and pos.y() > y - h / 2 and pos.y() < y + h / 2

    def detect_and_display(self):
        ret, initial_frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(initial_frame, 1)

        # Convert frame to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Run YOLO detection
        results = self.model(frame_rgb, classes=[0], verbose=False)[0]

        # Prepare detections for DeepSORT
        detections = []
        for box in results.boxes.data:
            x1, y1, x2, y2, conf, cls = box.tolist()
            detections.append([[x1, y1, x2 - x1, y2 - y1], conf, int(cls)])

        # Update tracker 
        tracked_objects = self.tracker.update_tracks(detections, frame=frame_rgb)
     
        # Convert frame to QImage for display
        height, width, channel = frame_rgb.shape
        bytes_per_line = channel * width
        q_image = QImage(frame_rgb.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
        
        painter = QPainter()
        painter.begin(q_image)

        if not self.show_image:
            painter.fillRect(0, 0, width, height, Qt.GlobalColor.white)

        pen = QPen(Qt.GlobalColor.green, 2)
        painter.setPen(pen)

        confirmed_ids = [t.track_id for t in tracked_objects if t.is_confirmed()]
        for track_id in list(particp_dict.keys()):
            # Delete old ids
            if track_id not in confirmed_ids:
                del particp_dict[track_id]
                # del self.history_dict[track_id]

        for track in tracked_objects: # Fix according to the above...
            if not track.is_confirmed():
                continue

            track_id = track.track_id

            x, y, w, h = map(int, track.to_tlwh())
            xx = x + w / 2
            yy = y + h / 2
            
            # Δεύτερο φίλτρο Kalman για το  κέντρο. Καλύτερο αποτέλεσμα
            self.kalman.predict()
            self.kalman.update([xx, yy])
            center = self.kalman.get_state()[:2]

            # # A moving average after Kalman
            # # One average per participant...
            # if track_id not in particp_dict:
            #     self.history_dict[track_id] = deque(maxlen=5)
            # self.history_dict[track_id].append(center) 
            # center = np.mean(self.history_dict[track_id], axis=0)
            # xx, yy = center[0], center[1]


            if track_id not in particp_dict:
                participant = Participant(track_id, track_id, xx, yy, w, h)
                particp_dict[track_id] = participant
                
            else :
                particp_dict[track_id].x = xx
                particp_dict[track_id].y = yy
                particp_dict[track_id].w = w
                particp_dict[track_id].h = h

            if self.show_image:
                # Fill if needed
                if track_id in particp_dict:
                    pp = particp_dict[track_id]
                    if pp.highlighted:
                        color = QColor(0, 0, 255, 32)  # RGBA: red=0, green=0, blue=255, alpha=128
                        painter.setBrush(color)

                # Draw  rectangle
                painter.drawRect(x, y, w, h)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                

            # Draw ID text
            painter.setPen(Qt.GlobalColor.blue)
            font = self.font()
            painter.setFont(font)
            text_id = particp_dict[track_id].name #"ID" + str(track_id)
            metrics = QFontMetrics(font)
            id_text_width = metrics.horizontalAdvance(text_id)
            id_text_height = metrics.height()

            xxx = int(xx)
            yyy = int(yy)

            painter.drawText(xxx -  id_text_width // 2, yyy + id_text_height + 3, text_id)
      
            painter.setBrush(Qt.GlobalColor.magenta)
            painter.drawEllipse(xxx - 5, int(yyy) - 5, 10, 10)
            
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Reset pen for rectangles
            painter.setPen(QPen(Qt.GlobalColor.green, 2))

        # Draw lines (outside the tracking loop is better...)
        for pp in itertools.combinations(particp_dict.values(), 2):
            p1 = QPoint(int(pp[0].x), int(pp[0].y))
            p2 = QPoint(int(pp[1].x), int(pp[1].y))
            painter.drawLine(p1,p2)

        painter.end()

        # Convert QImage to QPixmap and display
        pixmap = QPixmap.fromImage(q_image).scaled(self.canvas_width, self.canvas_height, Qt.AspectRatioMode.KeepAspectRatio)
        self.video_label.setPixmap(pixmap)

        logging.info(json.dumps(list(particp_dict.values()), cls=CustomEncoder, indent=4))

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

def main():
    # TODO sys.argv <- θέλουμε command line args; αλλιώς app = QApplication([])
    app = QApplication(sys.argv)
    # loop = QEventLoop(app)
    # asyncio.set_event_loop(loop)
    window = VideoWindow()
    # hidden by default
    window.show()
    # event loop (app.exec())
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
