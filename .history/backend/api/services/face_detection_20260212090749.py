import cv2
from ultralytics import YOLO

# Load YOLOv8 model once
yolo_model = YOLO("yolov8n.pt")  # lightweight, fast

def detect_faces_and_people(frame):
    """
    Detect people in a frame using YOLOv8
    Returns bounding boxes
    """
    results = yolo_model(frame)

    detections = []

    for result in results:
        for box in result.boxes:
            cls = int(box.cls[0])
            confidence = float(box.conf[0])

            # Class 0 = person
            if cls == 0 and confidence > 0.5:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                detections.append((x1, y1, x2, y2, confidence))

    return detections
