import cv2

from ultralytics import YOLO
#import json

def trackit():
    # Load the YOLO11 model
    model = YOLO("yolo11n.pt")

    # results = model.track("./image.jpg")
    # for result in results:
    #     result.save_txt("output.txt")
    #     result.show()


    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    ids = {}
    # Loop through the video frames
    while cap.isOpened():
        # Read a frame from the video
        success, frame = cap.read()
        

        if success:
            # Run YOLO11 tracking on the frame, persisting tracks between frames
            #results = model(frame)
            results = model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False)

            first_result = results[0]  # First frame's detection and tracking data
            
            boxes = first_result.boxes  # Bounding boxes

            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()  # Bounding box coordinates
                conf = box.conf[0].item()  # Confidence score
                cls = int(box.cls[0].item())  # Class ID
                if cls == 0 and conf > 0.5: # COnfidence...
                    track_id = int(box.id[0].item()) if box.id is not None else None  # Track ID
                    x = .5 * (x1+x2)
                    y = .5 * (y1+y2)
                    client_info={'name':str(track_id),'position':{'x':x,'y':y}}
                    
                    # Not used so far...
                    if track_id not in ids:
                        command_id = 1 # New client (Init)
                    else:
                        command_id = 2
                        ids.append(track_id) # update client (Move)
                    
                    yield client_info
                            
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

    def getResults(results):
        pass