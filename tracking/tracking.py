import cv2

from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

import tkinter as tk
from PIL import Image, ImageTk
from queue import Queue

# Function to convert OpenCV image to Tkinter format
def cv2_to_tkinter(frame):
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(frame_rgb)
    return ImageTk.PhotoImage(pil_image)


def trackit():
    model = YOLO("yolo11n.pt")
    tracker = DeepSort(200)
    ids = {}
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    def update_frame():
        success, frame = cap.read()
        if success:
            results = model.track(frame, persist=True, verbose=False, conf=0.5, classes=[0])
            frame_data = None

            if results:
                first_result = results[0]
                boxes = first_result.boxes

                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    w, h = x2 - x1, y2 - y1
                    conf = box.conf[0].item()
                    cls = int(box.cls[0].item())
                    bbs = [([x1, y1, w, h], conf, cls)]
                    tracks = tracker.update_tracks(bbs, frame=frame)

                    track_id = None
                    if box.id is not None and len(box.id) > 0:
                        track_id = int(box.id[0].item())

                    for track in tracks:
                        if not track.is_confirmed():
                            continue
                        track_id = track.track_id

                        x, y = 0.5 * (x1 + x2), 0.5 * (y1 + y2)

                        command_id = 2 if track_id in ids else 1  # 1: New, 2: Existing
                        client_info = {'name': track_id, 'position': {'x': x, 'y': y}}
                        ids[track_id] = client_info
                        command = {'id': command_id, 'operant': client_info}
                        frame_data = command # Instead of    frame_data.append(command)

    
                        # data_queue.put(frame_data)  # Use thread-safe Queue to pass data

            tk_image = cv2_to_tkinter(frame)
            canvas.delete("all")
            canvas.create_image(0, 0, anchor=tk.NW, image=tk_image)
            canvas.image = tk_image

            for track_id, info in ids.items():
                xx, yy = info['position']['x'], info['position']['y']
                canvas.create_rectangle(xx, yy, xx + 20, yy + 20, fill="blue")

        root.after(10, update_frame)

    root = tk.Tk()
    root.title("Canvas with Image")
    canvas = tk.Canvas(root, width=640, height=480)
    canvas.pack()
    update_frame()
    root.mainloop()
    cap.release()


if __name__ == "__main__":
 

    # Run Tkinter in the main thread
    trackit()
