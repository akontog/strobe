import sys
import cv2
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt6.QtGui import QPixmap, QImage, QPainter, QPen, QFontMetrics
from PyQt6.QtCore import QTimer, Qt
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

class Shape:
    pass

class Point:
    def __init__(self, id, name, x, y):
        self.id = id
        self.name = name
        self.x = x
        self.y = y

class Participant (Point):
    def __init__(self, id, name, x, y, w, h):
        super.__init(id,name,x,y)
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

def get_center(x, y, w, h):
    return x + 0.5 * w, y + 0.5 * h

def is_in(x, y, w, h, x1, y1):
    return x1 > x and x1 < x + w and y1 > y and y1 < y + h


particp_dict={}

class VideoWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YOLO11 Object Detection with IDs - PyQt6")
        self.canvas_width = 640
        self.canvas_height = 480
        self.show_image = True

        # Load YOLO model
        self.model = YOLO("yolo11n.pt")  # Update if "yolo11n.pt" exists

        # Initialize DeepSORT tracker
        self.tracker = DeepSort(max_age=10)

        # Open webcam
        self.cap = cv2.VideoCapture(0)

        # Set up UI
        self.setup_ui()

        # Timer for updating frames
        self.timer = QTimer()
        self.timer.timeout.connect(self.detect_and_display)
        self.timer.start(10)

    def setup_ui(self):
        # Video display label
        self.video_label = QLabel(self)
        self.video_label.setFixedSize(self.canvas_width, self.canvas_height)

        # Control button
        self.toggle_button = QPushButton("Εμφάνιση εικόνας", self)
        self.toggle_button.setStyleSheet("font-size: 16px;")
        self.toggle_button.clicked.connect(self.toggle_show_image)

        # Lines button
        # self.line_button = QPushButton("Εισαγωγή γραμμής", self)

        # Layouts
        control_layout = QVBoxLayout()
        control_layout.addWidget(self.toggle_button, alignment=Qt.AlignmentFlag.AlignCenter)
        # control_layout.addWidget(self.line_button, alignment=Qt.AlignmentFlag.AlignCenter)
        

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.video_label)
        main_layout.addLayout(control_layout)

        self.setLayout(main_layout)

    def toggle_show_image(self):
        self.show_image = not self.show_image
        if self.show_image:
            self.toggle_button.setText("Απόκρυψη εικόνας")
        else:
            self.toggle_button.setText("Εμφάνιση εικόνας")
#        self.toggle_button.adjustSize()


    def mouse_pressed_event(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position().toPoint()  # Qt6 uses event.position()
            print(f"Mouse pressed at: {pos.x()}, {pos.y()}")
            self.mouse_pos = pos
            self.update()  # Trigger repaint if needed
    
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

        # Draw on image
        if not self.show_image:
            painter = QPainter()
            painter.begin(q_image)
            painter.fillRect(0, 0, width, height, Qt.GlobalColor.white)
            painter.end()

        painter = QPainter()
        painter.begin(q_image)
        pen = QPen(Qt.GlobalColor.green, 2)
        painter.setPen(pen)

        for track in tracked_objects:
            if not track.is_confirmed():
                continue

            track_id = track.track_id
            x, y, w, h = map(int, track.to_tlwh())

            # Draw rectangle
            painter.drawRect(x, y, w, h)

            # Draw ID text
            painter.setPen(Qt.GlobalColor.blue)
            font = self.font()
            painter.setFont(font)
            text_id = "ID" + str(track_id)
            metrics = QFontMetrics(font)
            id_text_width = metrics.horizontalAdvance(text_id)
            id_text_height = metrics.height()

            painter.drawText(x + (w - id_text_width) // 2, y +  h //2 + id_text_height + 3, text_id)

            # Draw center point
            c_x, c_y = get_center(x, y, w, h)
      
            painter.setBrush(Qt.GlobalColor.magenta)
            painter.drawEllipse(int(c_x) - 5, int(c_y) - 5, 10, 10)
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Reset pen for rectangles
            painter.setPen(QPen(Qt.GlobalColor.green, 2))

        painter.end()

        # Convert QImage to QPixmap and display
        pixmap = QPixmap.fromImage(q_image).scaled(self.canvas_width, self.canvas_height, Qt.AspectRatioMode.KeepAspectRatio)
        self.video_label.setPixmap(pixmap)

    def closeEvent(self, event):
        self.cap.release()
        event.accept()

def main():
    app = QApplication(sys.argv)
    window = VideoWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
