import cv2

from ultralytics import YOLO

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

    # Loop through the video frames
    while cap.isOpened():
        # Read a frame from the video
        success, frame = cap.read()
        

        if success:
            # Run YOLO11 tracking on the frame, persisting tracks between frames
            #results = model(frame)
            results = model.track(frame, persist=True, tracker="bytetrack.yaml")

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