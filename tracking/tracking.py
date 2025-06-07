# object detection
from ultralytics import YOLO
# object tracking
from deep_sort_realtime.deepsort_tracker import DeepSort
import logging
from datetime import datetime
import json
import itertools
import cv2
from centerkalman import CenterKalman
from namedialog import TextInputDialog
from participants import EmbodiedParticipant, CustomEncoder
from PyQt6.QtCore import  Qt,QPoint

from PyQt6.QtGui import QPixmap, QImage, QPainter, QPen, QColor
from PyQt6.QtCore import QTimer
class Tracking:
    def __init__(self,MainWindow):
        self.mainwindow = MainWindow
        # Load YOLO model
        self.model = YOLO("yolo11n.pt")  # Update if "yolo11n.pt" exists

        # Initialize DeepSORT tracker
        self.tracker = DeepSort(max_iou_distance=0.8, max_age = 50, n_init=15)

        # Second kalman filter
        self.kalman = CenterKalman()

        # Moving average
        #self.history_dict = {} #deque(maxlen=5) # One queue per participant
        # Open webcam
        self.cap = cv2.VideoCapture(0)
        # Generate log filename with date and time
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        log_filename = f'log/snapshot_{timestamp}.log'
        # Stores tracked participants by ID
        self.particp_dict = {}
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


    def detect_and_display(self):

        # if participants change (full gui refresh) or just move around
        full_refresh = False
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
            # yolo returns upleft and bottomright corner. 
            # change it to upleft, width, height
            detections.append([[x1, y1, x2 - x1, y2 - y1], conf, int(cls)])

         # Update tracker 
        tracked_objects = self.tracker.update_tracks(detections, frame=frame_rgb)
     
        # Convert frame to QImage for display
        height, width, channel = frame_rgb.shape
        bytes_per_line = channel * width
        q_image = QImage(frame_rgb.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
        self.painter = QPainter()
        self.painter.begin(q_image)
        # If image hidden a white rectangle hiding it
        if not self.mainwindow.settings['visible_image']:
            self.painter.fillRect(0, 0, width, height, Qt.GlobalColor.white)

        pen = QPen(Qt.GlobalColor.green, 2)
        self.painter.setPen(pen)

        confirmed_ids = [t.track_id for t in tracked_objects if t.is_confirmed()]
        for track_id in list(self.particp_dict.keys()):
            # Delete old ids
            if track_id not in confirmed_ids:
                # full refresh, a participant is deleted
                full_refresh = True
                del self.particp_dict[track_id]
                # del self.history_dict[track_id]

        for track in tracked_objects: # Fix according to the above...
            if not track.is_confirmed():
                continue

            track_id = track.track_id
            # upleft corner (x,y)
            x, y, w, h = map(int, track.to_tlwh())
            # center (xc, yc)
            xc = x + w / 2
            yc = y + h / 2
           

            # Δεύτερο φίλτρο Kalman για το  κέντρο. Καλύτερο αποτέλεσμα
            self.kalman.predict()
            self.kalman.update([xc, yc])
            center = self.kalman.get_state()[:2]

            # # A moving average after Kalman
            # # One average per participant...
            # if track_id not in particp_dict:
            #     self.history_dict[track_id] = deque(maxlen=5)
            # self.history_dict[track_id].append(center) 
            # center = np.mean(self.history_dict[track_id], axis=0)
            # xx, yy = center[0], center[1]


            if track_id not in self.particp_dict:
                # new participant, a full refresh
                full_refresh = True
                participant = EmbodiedParticipant(xc, yc, w, h,track_id, track_id)
                self.particp_dict[track_id] = participant    
            else:
                self.particp_dict[track_id].update(xc,yc,w,h)
            self.particp_dict[track_id].draw(self.painter,self.mainwindow.settings['visible_rects'])
            

        # Draw lines (outside the tracking loop is better...)
        if self.mainwindow.settings['visible_connections']:
            for pp in itertools.combinations(self.particp_dict.values(), 2):
                p1 = QPoint(int(pp[0].getX()), int(pp[0].getY()))
                p2 = QPoint(int(pp[1].getX()), int(pp[1].getY()))
                self.painter.drawLine(p1,p2)
        if self.mainwindow.activity!=None:
            self.mainwindow.activity.draw_shapes(self.painter)
        self.painter.end()

        # Convert QImage to QPixmap and display
        #pixmap = QPixmap.fromImage(q_image).scaled(
        #    self.mainwindow.canvas_width, self.mainwindow.canvas_height, Qt.AspectRatioMode.KeepAspectRatio)
        mypixmap = QPixmap.fromImage(q_image)

        self.mainwindow.canvases[0].setPixmap(mypixmap)

        # write in log file
        logging.info(json.dumps(list(self.particp_dict.values()), cls=CustomEncoder, indent=4))
        # update gui with new values
        self.mainwindow.refresh(full_refresh)