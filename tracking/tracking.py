import cv2
import tkinter as tk
from tkinter import font
from PIL import Image, ImageTk
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

class Shape:
    pass

class Point:
    def __init__(self, id,  name, x,y):
        self.id = id
        self.name = name
        self.x = x
        self.y = y

class Participant:
    def __init__(self, id,  name, x,y,w,h):
        self.id = id
        self.name = name
        self.x = x
        self.y = y
        self.w = w
        self.h =h 

class Segment(Shape):
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2

class Triangle(Shape):
    def __init__(self, p1, p2, p3):
        self.p1 = p1
        self.p2 = p2
        self.p3 = p3

class Line(Shape):
    def __init__(self, a, b):
        pass

def get_center(x, y, w, h):
    return x + .5 * w,  y + .5 * h

def is_in(x, y, w, h, x1, y1):
    return x1 > x and x1 < x + w and y1 > y and y1 < y + h

showImage = True

# Load YOLO model (replace with "yolo11n.pt" if available)
model = YOLO("yolo11n.pt")  # Update if "yolo11n.pt" exists

# Initialize DeepSORT tracker
tracker = DeepSort(max_age=10)

# Initialize Tkinter window
window = tk.Tk()
window.title("YOLO11 Object Detection with IDs")

# Set up canvas
canvas_width, canvas_height = 640, 480
canvas = tk.Canvas(window, width=canvas_width, height=canvas_height)
canvas.pack()

control =  tk.Frame(window, bg="lightgray", padx=10, pady=10)
control.pack()

def toggle_show_image(event):
    global showImage
    showImage = not showImage


button = tk.Button(control, text="Video preview", font=("Deja Vu",16))
button.pack()

button.bind("<Button-1>", toggle_show_image)
# Open webcam
cap = cv2.VideoCapture(0)

def detect_and_display():
    ret, frame = cap.read()
    if not ret:
        return

    # Convert frame to RGB
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Run YOLO detection
    results = model(frame_rgb,classes=[0], verbose=False)[0]

    # Prepare detections for DeepSORT
    detections = []
    for box in results.boxes.data:
        x1, y1, x2, y2, conf, cls = box.tolist()
        detections.append([[x1, y1, x2 - x1, y2 - y1], conf, int(cls)])

    # Update tracker
    tracked_objects = tracker.update_tracks(detections, frame=frame_rgb)

    # Convert frame to ImageTk format
    image = Image.fromarray(frame_rgb)
    image = image.resize((canvas_width, canvas_height))  # Resize to fit canvas
    image_tk = ImageTk.PhotoImage(image=image)

    # Update canvas with new image
    canvas.delete("all")  # Clear previous drawings
    if showImage:
        canvas.create_image(0, 0, anchor=tk.NW, image=image_tk)
    else:
        canvas.create_rectangle(0, 0, canvas.winfo_reqwidth(), canvas.winfo_reqheight(), fill="white", outline="white")

    window.image_tk = image_tk  # Prevent garbage collection

    # Draw bounding boxes and IDs on the Tkinter canvas
    for track in tracked_objects:
        if not track.is_confirmed():
            continue
        track_id = track.track_id
        x, y, w, h = map(int, track.to_tlwh())

        # Draw bounding box on Tkinter canvas
        canvas.create_rectangle(x, y, x + w, y + h, outline="green", width=2)

        # Display object ID
        canvas.create_text(x + w // 2, y - 10, text=f"ID: {track_id}",
                           fill="blue", font=("Arial", 12, "bold"))

        c_x, c_y = get_center(x,y,w,h)

        canvas.create_oval(c_x-5, c_y-5, c_x + 5, c_y + 5, fill="blue")

    # Repeat after a short delay
    window.after(10, detect_and_display)

# Start detection loop
detect_and_display()
window.mainloop()

# Release resources
cap.release()
