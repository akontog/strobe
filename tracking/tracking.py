import cv2
import asyncio
import websockets
import json

from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

import tkinter as tk
from PIL import Image, ImageTk

# Function to convert OpenCV image to Tkinter format
def cv2_to_tkinter(frame):
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(frame_rgb)
    return ImageTk.PhotoImage(pil_image)

async def send_data(websocket, data):
    await websocket.send(json.dumps(data))

async def websocket_handler(uri, queue):
    async with websockets.connect(uri) as websocket:
        while True:
            data = await queue.get()
            await send_data(websocket, data)

async def trackit():
    model = YOLO("yolo11n.pt")
    tracker = DeepSort(200)
    ids = {}
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    root = tk.Tk()
    root.title("Canvas with Image")
    canvas = tk.Canvas(root, width=640, height=480)
    canvas.pack()

    queue = asyncio.Queue()
    uri = "ws://localhost:8765"  # Adjust as needed
    asyncio.create_task(websocket_handler(uri, queue))

    def update_frame():
        success, frame = cap.read()
        if success:
            results = model.track(frame, persist=True, verbose=False, conf=0.5, classes=[0])
            first_result = results[0]
            boxes = first_result.boxes
            frame_data = []

            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                w, h = x2 - x1, y2 - y1
                conf = box.conf[0].item()
                cls = int(box.cls[0].item())
                bbs = [([x1, y1, w, h], conf, cls)]
                tracks = tracker.update_tracks(bbs, frame=frame)
                track_id = int(box.id[0].item()) if box.id is not None else None

                for track in tracks:
                    if not track.is_confirmed():
                        continue
                    track_id = track.track_id
                    x, y = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
                    client_info = {'id': track_id, 'position': {'x': x, 'y': y}}
                    ids[track_id] = client_info
                    frame_data.append(client_info)

            if frame_data:
                asyncio.create_task(queue.put(frame_data))

            tk_image = cv2_to_tkinter(frame)
            canvas.delete("all")
            canvas.create_image(0, 0, anchor=tk.NW, image=tk_image)
            canvas.image = tk_image

            for id in ids:
                xx, yy = ids[id]['position']['x'], ids[id]['position']['y']
                canvas.create_rectangle(xx, yy, xx+20, yy+20, fill="blue")

        root.after(10, update_frame)

    update_frame()
    root.mainloop()
    cap.release()

if __name__ == "__main__":
    asyncio.run(trackit())
