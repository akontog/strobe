import cv2
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort
import tkinter as tk
from PIL import Image, ImageTk


# Convert OpenCV image to Tkinter format
def cv2_to_tkinter(frame):
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(frame_rgb)
    return ImageTk.PhotoImage(pil_image)

ids = {}

def inside(x, y, x1,y1,x2,y2):
    return x > x1 and x <x2 and y > y1 and y < y2

def click_canvas(event):
     for track_id, info in ids.items():
        xx, yy, xx1, yy1 = info['position']['x'], info['position']['y'], info['position']['x2'], info['position']['y2']
        if inside(event.x, event.y, xx, yy, xx1, yy1):
            print(track_id)
            info['name'] = "name!"


def trackit():
    model = YOLO("yolo11n.pt")
    tracker = DeepSort(max_age=50, n_init=3, nn_budget=100)  # Adjusted params


    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)
    

    def update_frame():
        success, frame = cap.read()
        if success:
            results = model.track(frame, tracker="bytetrack.yaml", persist=True, verbose=False, conf=0.5, classes=[0])

            if results:
                first_result = results[0]
                boxes = first_result.boxes

                # Collect all detections
                bbs = []
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    track_id = box.id ##
                    print(track_id)
                    w, h = x2 - x1, y2 - y1
                    conf = box.conf[0].item()
                    cls = int(box.cls[0].item())
                    bbs.append(([x1, y1, w, h], conf, cls))  # 🛠 Add all detections

                # Update Deep SORT with all objects
                # tracks = tracker.update_tracks(bbs, frame=frame)

                # for track in tracks:
                #     if not track.is_confirmed():
                #         continue
                #     track_id = track.track_id
                #     x1, y1, x2, y2 = track.to_tlbr()
                    
                ids[track_id] = {'name': track_id, 'position': {'x': x1, 'y': y1, 'x2': x2, 'y2': y2}}

            # Display results in Tkinter
            tk_image = cv2_to_tkinter(frame)
            canvas.delete("all")
            canvas.create_image(0, 0, anchor=tk.NW, image=tk_image)
            canvas.image = tk_image

            # Draw bounding boxes
            for track_id, info in ids.items():
                xx, yy, xx1, yy1 = info['position']['x'], info['position']['y'], info['position']['x2'], info['position']['y2']
                canvas.create_rectangle(xx, yy, xx1, yy1, outline="blue", width=4)
                xxx, yyy = (xx + xx1) / 2, (yy + yy1) / 2
                canvas.create_rectangle(xxx-5, yyy-5, xxx+5, yyy+5, fill="blue")
                canvas.create_text(xxx,yyy+15,fill="darkblue",font="Times 18", text=info['name'])

        root.after(10, update_frame)

    root = tk.Tk()
    root.title("Multi-Object Tracking")
    canvas = tk.Canvas(root, width=640, height=480)
    canvas.pack()
    canvas.bind("<Button-1>",click_canvas,)
    update_frame()
    root.mainloop()
    cap.release()

if __name__ == "__main__":
    trackit()
