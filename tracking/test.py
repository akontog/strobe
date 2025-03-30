import cv2

from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort


import tkinter as tk
from PIL import Image, ImageTk

# Function to convert OpenCV image to Tkinter format
def cv2_to_tkinter(frame):
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # Convert BGR to RGB
    pil_image = Image.fromarray(frame_rgb)  # Convert to PIL Image
    tk_image = ImageTk.PhotoImage(pil_image)  # Convert to Tkinter format
    return tk_image

def trackit():
    ###################### Yolo/ Deepsort init #############
    # Load the YOLO11 model
    model = YOLO("yolo11n.pt")

    #cap = cv2.VideoCapture(0)


    tracker = DeepSort(200) #  Maximum available!!

    ids = {}

    # Create a Tkinter window
    root = tk.Tk()
    root.title("Webcam with Line")

    # Create a Canvas to hold the image and line
    canvas = tk.Canvas(root, width=640, height=480)
    canvas.pack()

    # Open the webcam
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    def update_frame():
        success, frame = cap.read()
        if success:

        # Run YOLO11 tracking on the frame, persisting tracks between frames
            #results = model(frame) 
            # Only detect persons with confidence 0.5 or more
            results = model.track(frame,  persist=True,  verbose=False, conf=0.5, classes=[0])

            first_result = results[0]  # First frame's detection and tracking data

            boxes = first_result.boxes  # Bounding boxes

            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()  # Bounding box coordinates
                w = x2-x1
                h = y2-y1

                conf = box.conf[0].item()  # Confidence score
                cls = int(box.cls[0].item())  # Class ID

                bbs = [([x1,y1, w, h], conf, cls)]
                tracks = tracker.update_tracks(bbs, frame=frame) 

                track_id = int(box.id[0].item()) if box.id is not None else None  # Track ID
                # x = .5 * (x1+x2)
                # y = .5 * (y1+y2)
                
                for track in tracks:

                    if not track.is_confirmed():
                        continue
                    if track_id != track.track_id:
                        print()
                    
                    track_id = track.track_id
                    
                    # Maybe rectify motion
                    x = .5 * (x1 + x2)
                    y = .5 * (y1 + y2)

                    client_info = {'name': str(track_id), 'position': {'x': x, 'y': y}}

                    # Handle new or existing clients
                    if track_id not in ids:
                        command_id = 1  # New client (Init)
                        ids[track_id] = client_info  # Store client info
                    else:
                        command_id = 2  # Update client (Move)
                        ids[track_id] = client_info  # Update client position

                    # Sos needed only for online.
                    print("?????????????")
                    print(client_info)
                    yield client_info  # Return the client info for processing or visualization

            tk_image = cv2_to_tkinter(frame)  # Convert OpenCV image to Tkinter format
            
            # Clear the canvas before drawing
            canvas.delete("all")

            # Display the new image
            canvas.create_image(0, 0, anchor=tk.NW, image=tk_image)
            canvas.image = tk_image  # Keep reference to prevent garbage collection

            # Draw a horizontal line above the image
            for id in ids:
                xx = ids[id]['position']['x']
                yy = ids[id]['position']['y']
                canvas.create_rectangle(xx,yy, xx+20, yy+20, fill="blue")

        root.after(10, update_frame)  # Update every 10ms

    # Start updating frames
    update_frame()

    # Run the Tkinter main loop
    root.mainloop()

    # Release the video capture
    cap.release()

if __name__ == "__main__":
    trackit()