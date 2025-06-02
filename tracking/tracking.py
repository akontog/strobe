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

from PyQt6.QtGui import QAction,QIcon,QCursor
from PyQt6.QtWidgets import ( QApplication, QMainWindow, QWidget,
    QVBoxLayout, QFileDialog, QToolBar,QStackedWidget, QMessageBox)
from PyQt6.QtGui import QPixmap, QImage, QPainter, QPen, QFontMetrics, QColor
from PyQt6.QtCore import QTimer, Qt, QEvent, QPoint,QTranslator, QCoreApplication

# from qasync import QEventLoop, asyncSlot
# object detection
from ultralytics import YOLO
# object tracking
from deep_sort_realtime.deepsort_tracker import DeepSort

from namedialog import TextInputDialog
from info import Participant, CustomEncoder
from shapes import Point,Line,Polygon,Activity
from centerkalman import CenterKalman
from canvas import CanvasWidget, CameraWidget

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
class MainWindow(QMainWindow):
    def __init__(self, working_view='camera',edit_mode='move',
                 language='el',visible_connections=True,visible_image=True,visible_rects=False):
        super().__init__()
        
        self.setMouseTracking(True)
        self.setWindowTitle('strobe')
        self.activity = None
        self.canvas_width = 600
        self.canvas_height = 480
        self.translator = QTranslator()
        if language=='el':
            self.translator.load("translations/el.qm")
        else:
            self.translator.load("translations/en.qm")
        QCoreApplication.installTranslator(self.translator)

        self.settings = {
            'working_view': working_view, # Working view 'camera', 'edit'
            'edit_mode': edit_mode, # Edit mode 'move', 'participant'
            'visible_image': True, # True, False
            'visible_connections': visible_connections, # True, False
            'visible_rects': visible_rects, # True, False
            'language': language, # 'el', 'en'
        }
        # Load YOLO model
        self.model = YOLO("yolo11n.pt")  # Update if "yolo11n.pt" exists

        # Initialize DeepSORT tracker
        self.tracker = DeepSort(max_iou_distance=0.8, max_age = 50, n_init=15)

        # Second kalman filter
        self.kalman = CenterKalman()

        # Moving average
        #self.history_dict = {} #deque(maxlen=5) # One queue per participant

        # Open webcam
        #if mode=='camera':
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

    #### Gui ####
    def setup_ui(self):
        # Video display label and edit label
        self.canvases = [CameraWidget(self),CanvasWidget(self)]
        self.stack_widget = QStackedWidget()
        
        for canvas in self.canvases:
            canvas.setFixedSize(self.canvas_width, self.canvas_height)
            self.stack_widget.addWidget(canvas)

        # Layouts
        self.main_layout = QVBoxLayout()
        self.main_layout.addWidget(self.stack_widget)

        if self.settings['working_view'] == "edit":
            self.stack_widget.setCurrentIndex(1)  # shows canvas
        else:
            self.stack_widget.setCurrentIndex(0)  # shows video

        self.central_widget = QWidget()
        self.central_widget.setLayout(self.main_layout)
        self.setCentralWidget(self.central_widget)
        self.init_actions()
        self.init_tool_bar()
        self.init_menu_bar()
        #self.getAct4()
    # init actions and shortcuts
    def init_actions(self):
        
        # ----- File Menu Actions -----
        self.open_activity_action = QAction(self.tr("Open Activity"), self)
        self.open_activity_action.setShortcut("Ctrl+A")
        self.open_activity_action.triggered.connect(self.action_open_activity)
        self.addAction(self.open_activity_action)

        self.exit_action = QAction(self.tr("Exit"), self)
        self.exit_action.setShortcut("Ctrl+X")
        self.exit_action.triggered.connect(self.close)
        self.addAction(self.exit_action)
        
         # ----- Edit Menu Actions -----
        self.edit_move_action = QAction(self.tr("Move"), self, checkable=True)
        self.edit_move_action.setShortcut("Ctrl+M")
        self.edit_move_action.triggered.connect(lambda: self.action_edit_mode('move'))
        self.addAction(self.edit_move_action)
        self.edit_participants_action = QAction(self.tr("Edit Participant"), self, checkable=True)
        self.edit_participants_action.setShortcut("Ctrl+P")
        self.edit_participants_action.triggered.connect(lambda: self.action_edit_mode('participant'))
        self.addAction(self.edit_participants_action)
        if self.settings['edit_mode']=='move':
            self.edit_move_action.setChecked(True)
        elif self.settings['edit_mode']=='participant':
            self.edit_participants_action.setChecked(True)
        self.edit_actions = {'move': self.edit_move_action, 'participant': self.edit_participants_action}

        # ----- View Menu Actions-----
        self.toggle_show_image = QAction(self.tr("Show Image"), self, checkable=True)
        self.toggle_show_image.setShortcut("Ctrl+I")
        
        if self.settings['visible_image']:
            self.toggle_show_image.setChecked(True)
        self.toggle_show_image.triggered.connect(self.action_toggle_show_image)
        self.addAction(self.toggle_show_image)
        
        
        self.toggle_lines_action = QAction(self.tr("Connections"), self, checkable=True)
        self.toggle_lines_action.setShortcut("Ctrl+L")
        if self.settings['visible_connections']:
            self.toggle_lines_action.setChecked(True)
        self.toggle_lines_action.triggered.connect(self.action_toggle_lines)
        self.addAction(self.toggle_lines_action)
        
        self.toggle_rectangles_action = QAction(self.tr("Rectangles"), self, checkable=True)
        self.toggle_rectangles_action.setShortcut("Ctrl+R")
        if self.settings['visible_rects']:
            self.toggle_rectangles_action.setChecked(True)
        self.toggle_rectangles_action.triggered.connect(self.action_toggle_rects)
        self.addAction(self.toggle_rectangles_action)

        self.camera_view_action = QAction(self.tr("Camera Window"), self, checkable=True)
        self.camera_view_action.setShortcut("Ctrl+C")
        self.camera_view_action.triggered.connect(lambda: self.action_set_view('camera'))
        self.edit_view_action = QAction(self.tr("Edit Window"), self, checkable=True)
        self.edit_view_action.triggered.connect(lambda: self.action_set_view('edit'))
        self.edit_view_action.setShortcut("Ctrl+E")
        if self.settings['working_view']=='camera':
            self.camera_view_action.setChecked(True)
        elif self.settings['working_view']=='edit':
            self.edit_view_action.setChecked(True)
        self.view_actions = {'camera': self.camera_view_action, 'edit': self.edit_view_action}
        
        self.fullscreen_action = QAction(self.tr("Full Screen"), self)
        self.fullscreen_action.setShortcut("F11")
        self.fullscreen_action.triggered.connect(self.action_toggle_fullscreen)
        self.addAction(self.fullscreen_action)


        # ----- Help Menu Actions -----
        self.help_action = QAction(self.tr("Help"), self)
        self.help_action.setShortcut("F1")
        self.help_action.triggered.connect(self.show_help)

        

        self.el_action = QAction("Ελληνικά", self)
        self.en_action = QAction("English", self)

        self.el_action.triggered.connect(lambda: self.action_change_language("el"))
        self.en_action.triggered.connect(lambda: self.action_change_language("en"))
        


        self.about_action = QAction(self.tr("About"), self)
        self.about_action.triggered.connect(self.show_about)
        self.shortcut_info = [
            (self.open_activity_action, "Open Activity"),
            (self.exit_action, "Exit"),
            (self.edit_move_action, "Move"),
            (self.edit_participants_action, "Edit Participant"),
            (self.toggle_show_image, "Show Image"),
            (self.toggle_lines_action, "Connections"),
            (self.toggle_rectangles_action, "Rectangles"),
            (self.camera_view_action, "Camera Window"),
            (self.edit_view_action, "Edit Window"),
            (self.fullscreen_action, "Full Screen"),
            (self.help_action, "Help"),
        ]
    # Toolbar
    def init_tool_bar(self):
        self.toolbar = QToolBar(self.tr("Βασική Γραμμή Εργαλείων"))
        self.toolbar.setStyleSheet("""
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
        self.video_button = QAction(QIcon("icons/video.svg"),self.tr("Εμφάνιση εικόνας"), self, checkable=True)
        if self.settings['visible_image']:
            self.video_button.setChecked(True)
            self.video_button.setToolTip(self.tr("Hide Image"))
        else:
            self.video_button.setChecked(False)
            self.video_button.setToolTip(self.tr("Show Image"))
        self.video_button.triggered.connect(self.action_toggle_show_image)
        self.toolbar.addAction(self.video_button)

        #self.name_button = QAction(QIcon("icons/user.svg"),"Αλλαγή ονόματος", self)
        #self.name_button.setToolTip("Κάνε κλικ για να αλλάξεις το όνομα συμμετέχοντα")
        #self.toolbar.addAction(self.name_button)

        #view_menu.addAction(self.fullscreen_action)
        #self.addToolBar(self.toolbar)
    # Main menu bar
    def init_menu_bar(self):
        menu_bar = self.menuBar()

        # ----- File Menu -----
        self.file_menu = menu_bar.addMenu(self.tr("File"))
        self.open_file_menu = self.file_menu.addMenu(self.tr("Open"))
        self.open_file_menu.addAction(self.open_activity_action)
        self.file_menu.addSeparator()
        self.file_menu.addAction(self.exit_action)
        
        # ----- Edit Menu -----
        self.edit_menu = menu_bar.addMenu(self.tr("Edit"))
        self.edit_menu.addAction(self.edit_move_action)
        self.edit_menu.addAction(self.edit_participants_action)
        
        # ----- View Menu -----
        self.view_menu = menu_bar.addMenu(self.tr("View"))
        self.view_menu.addAction(self.toggle_lines_action)
        self.view_menu.addAction(self.toggle_rectangles_action)
        self.view_menu.addAction(self.toggle_show_image)
        self.view_menu.addSeparator()
        self.view_menu.addAction(self.camera_view_action)
        self.view_menu.addAction(self.edit_view_action)
        self.view_menu.addSeparator()
        self.view_menu.addAction(self.fullscreen_action)
        # ----- Help Menu -----
        self.help_menu = menu_bar.addMenu(self.tr("Help"))
        self.help_menu.addAction(self.el_action)
        self.help_menu.addAction(self.en_action)
        self.help_menu.addAction(self.help_action)
        self.help_menu.addAction(self.about_action)
    def update_language(self):
        self.file_menu.setTitle(self.tr("File"))
        self.open_file_menu.setTitle(self.tr("Open"))
        self.open_activity_action.setText(self.tr("Open Activity"))
        self.exit_action.setText(self.tr("Exit"))
        self.edit_menu.setTitle(self.tr("Edit"))
        self.edit_move_action.setText(self.tr("Move"))
        self.edit_participants_action.setText(self.tr("Edit Participant"))
        self.view_menu.setTitle(self.tr("View"))
        self.toggle_lines_action.setText(self.tr("Connections"))
        self.toggle_rectangles_action.setText(self.tr("Rectangles"))
        self.fullscreen_action.setText(self.tr("Full Screen"))
        self.camera_view_action.setText(self.tr("Camera Window"))
        self.edit_view_action.setText(self.tr("Edit Window"))
        self.help_menu.setTitle(self.tr("Help"))
        self.help_action.setText(self.tr("Help"))
        if self.settings['visible_image']:
            self.video_button.setToolTip(self.tr("Hide Image"))
        else:
            self.video_button.setToolTip(self.tr("Show Image"))
    
    def getAct4(self):
        with open('activities/activity2.json', "r", encoding="utf-8") as f:
            data = json.load(f)

            # Δημιουργία σημείων
            points = {}
            for pid, pinfo in data["points"].items():
                points[pid] = Point(
                    x=pinfo["x"],
                    y=pinfo["y"],
                    id=pid,
                    color=pinfo.get("color", "black"),
                    width=pinfo.get("width", 2)
                )
            # Δημιουργία σχημάτων
            shapes = []
            for item in data["shapes"]:
                if item["type"] == "point":
                    shapes.append(points[item["ref"]])

                elif item["type"] == "line":
                    p1, p2 = [points[pid] for pid in item["points"]]
                    shapes.append(Line(
                        p1, p2,
                        color=item.get("color", "black"),
                        width=item.get("width", 2)
                    ))

                elif item["type"] == "polygon":
                    poly_points = [points[pid] for pid in item["points"]]
                    shapes.append(Polygon(
                        poly_points,
                        color=item.get("color", "black"),
                        width=item.get("width", 2)
                    ))
            #print(len(points),len(shapes))
            self.activity = Activity(shapes)

    #### Gui Actions ####
    def action_open_activity(self):
        file_path, _ = QFileDialog.getOpenFileName(self, 'Open file', '.', "Activity Files (*.json)")
        if file_path:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

                # Δημιουργία σημείων
                points = {}
                for pid, pinfo in data["points"].items():
                    points[pid] = Point(
                        x=pinfo["x"],
                        y=pinfo["y"],
                        id=pid,
                        color=pinfo.get("color", "black"),
                        width=pinfo.get("width", 2)
                    )

                # Δημιουργία σχημάτων
                shapes = []
                for item in data["shapes"]:
                    if item["type"] == "point":
                        shapes.append(points[item["ref"]])

                    elif item["type"] == "line":
                        p1, p2 = [points[pid] for pid in item["points"]]
                        shapes.append(Line(
                            p1, p2,
                            color=item.get("color", "black"),
                            width=item.get("width", 2)
                        ))

                    elif item["type"] == "polygon":
                        poly_points = [points[pid] for pid in item["points"]]
                        shapes.append(Polygon(
                            poly_points,
                            color=item.get("color", "black"),
                            width=item.get("width", 2)
                        ))
                #print(len(points),len(shapes))
                self.activity = Activity(shapes)

    def action_toggle_lines(self):
        self.settings['visible_connections'] = not self.settings['visible_connections']
    def action_toggle_rects(self):
        self.settings['visible_rects'] = not self.settings['visible_rects']
    def action_toggle_fullscreen(self):
        if self.isFullScreen():
            self.menuBar().show()
            self.tool_bar.show()
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
            self.showFullScreen()
        else:
            self.menuBar().hide()
            self.toolbar.hide()
            self.setWindowFlags(Qt.WindowType.Window)
            self.showNormal()
    
    def action_edit_mode(self,mode):
        self.settings['edit_mode']=mode
        for key, action in self.edit_actions.items():
            action.setChecked(key == mode)
        if mode=='move':
            self.setCursor(QCursor(Qt.CursorShape.ArrowCursor ))
        elif mode=='participant':
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

    
    def action_set_view(self, mode):
        self.settings['working_view'] = mode
        for key, action in self.view_actions.items():
            action.setChecked(key == mode)
        if mode == "edit":
            self.stack_widget.setCurrentIndex(1)  # shows canvas
        else:
            self.stack_widget.setCurrentIndex(0)  # shows video
        self.update()
    
    def action_toggle_show_image(self):
        self.settings['visible_image'] = not self.settings['visible_image']
        if self.settings['visible_image']:
            self.video_button.setChecked(True)
            self.video_button.setToolTip(self.tr("Hide Image"))
        else:
            self.video_button.setChecked(False)
            self.video_button.setToolTip(self.tr("Show Image"))
        
    def action_change_language(self, lang_code):
        if lang_code == "el":
            self.translator.load("translations/el.qm")
        elif lang_code == "en":
            self.translator.load("translations/en.qm")

        QCoreApplication.installTranslator(self.translator)
        self.update_language()
    def show_about(self):
        QMessageBox.information(self, "About", "Αυτή είναι μια εφαρμογή ανίχνευσης συμμετεχόντων.\nandpapas, akontog © 2025")
    
    

    def show_help(self):
        help_text = "<h3>" + self.tr("Keyboard Shortcuts") + "</h3><ul>"
        for action, desc in self.shortcut_info:
            shortcut = action.shortcut().toString()
            if shortcut:
                help_text += f"<li><b>{self.tr(desc)}:</b> {shortcut}</li>"
        help_text += "</ul>"

        QMessageBox.information(self, self.tr("Help"), help_text)
      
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
        self.painter = QPainter()
        self.painter.begin(q_image)
        
        if not self.settings['visible_image']:
            self.painter.fillRect(0, 0, width, height, Qt.GlobalColor.white)

        pen = QPen(Qt.GlobalColor.green, 2)
        self.painter.setPen(pen)

        confirmed_ids = [t.track_id for t in tracked_objects if t.is_confirmed()]
        for track_id in list(self.canvases[0].particp_dict.keys()):
            # Delete old ids
            if track_id not in confirmed_ids:
                del self.canvases[0].particp_dict[track_id]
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


            if track_id not in self.canvases[0].particp_dict:
                participant = Participant(xx, yy, track_id, track_id,  w, h)
                self.canvases[0].particp_dict[track_id] = participant
                
            else:
                self.canvases[0].particp_dict[track_id].x = xx
                self.canvases[0].particp_dict[track_id].y = yy
                self.canvases[0].particp_dict[track_id].w = w
                self.canvases[0].particp_dict[track_id].h = h

            if self.settings['visible_rects']:
                # Fill if needed
                if track_id in self.canvases[0].particp_dict:
                    pp = self.canvases[0].particp_dict[track_id]
                    if pp.highlighted:
                        color = QColor(0, 0, 255, 32)  # RGBA: red=0, green=0, blue=255, alpha=128
                        self.painter.setBrush(color)
                # Draw  rectangle
                self.painter.drawRect(x, y, w, h)
                self.painter.setBrush(Qt.BrushStyle.NoBrush)
                

            # Draw ID text
            self.painter.setPen(Qt.GlobalColor.blue)
            font = self.font()
            self.painter.setFont(font)
            text_id = self.canvases[0].particp_dict[track_id].name #"ID" + str(track_id)
            metrics = QFontMetrics(font)
            id_text_width = metrics.horizontalAdvance(text_id)
            id_text_height = metrics.height()

            xxx = int(xx)
            yyy = int(yy)

            self.painter.drawText(xxx -  id_text_width // 2, yyy + id_text_height + 3, text_id)
      
            self.painter.setBrush(Qt.GlobalColor.magenta)
            self.painter.drawEllipse(xxx - 5, int(yyy) - 5, 10, 10)
            
            self.painter.setBrush(Qt.BrushStyle.NoBrush)

            # Reset pen for rectangles
            self.painter.setPen(QPen(Qt.GlobalColor.green, 2))

        # Draw lines (outside the tracking loop is better...)
        if self.settings['visible_connections']:
            for pp in itertools.combinations(self.canvases[0].particp_dict.values(), 2):
                p1 = QPoint(int(pp[0].x), int(pp[0].y))
                p2 = QPoint(int(pp[1].x), int(pp[1].y))
                self.painter.drawLine(p1,p2)
        if self.activity!=None:
            self.activity.draw_shapes(self.painter)
        self.painter.end()

        # Convert QImage to QPixmap and display
        pixmap = QPixmap.fromImage(q_image).scaled(self.canvas_width, self.canvas_height, Qt.AspectRatioMode.KeepAspectRatio)
        self.canvases[0].setPixmap(pixmap)
        logging.info(json.dumps(list(self.canvases[0].particp_dict.values()), cls=CustomEncoder, indent=4))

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
    window = MainWindow()
    # hidden by default
    window.show()
    # event loop (app.exec())
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
