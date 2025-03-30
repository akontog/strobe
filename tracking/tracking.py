import cv2

from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

#import json

def trackit():
    # Load the YOLO11 model
    model = YOLO("yolo11n.pt")

    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    tracker = DeepSort(200) #  Maximum available!!
    
    ids = {}
    # Loop through the video frames
    while cap.isOpened():
        # Read a frame from the video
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
                    
                    yield client_info  # Return the client info for processing or visualization
                
            # Visualize the results on the frame
            annotated_frame = results[0].plot()

            # Display the annotated frame
            cv2.imshow("YOLO11 Tracking", annotated_frame)

            # Break the loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        else:
            # Break the loop if the end of the video is reached
            break

    # Release the video capture object and close the display window
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    for _ in trackit():
        pass