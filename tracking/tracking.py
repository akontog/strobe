import cv2
import tkinter as tk
from PIL import Image, ImageTk
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

# Load YOLO model (replace with "yolo11n.pt" if available)
model = YOLO("yolo11n.pt")  # Update if "yolo11n.pt" exists

# Initialize DeepSORT tracker
tracker = DeepSort(max_age=10)

# Initialize Tkinter window
window = tk.Tk()
window.title("YOLO11 Object Detection with IDs (Tkinter Canvas)")

# Set up canvas
canvas_width, canvas_height = 640, 480
canvas = tk.Canvas(window, width=canvas_width, height=canvas_height)
canvas.pack()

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
    canvas.create_image(0, 0, anchor=tk.NW, image=image_tk)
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

    # Repeat after a short delay
    window.after(10, detect_and_display)

# Start detection loop
detect_and_display()
window.mainloop()

# Release resources
cap.release()
