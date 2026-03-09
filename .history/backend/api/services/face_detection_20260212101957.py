import cv2
from ultralytics import YOLO
from retinaface import RetinaFace

# Load YOLOv8 model (person detection)
yolo_model = YOLO("yolov8n.pt")

def detect_faces_retina(image_path):
    """
    Detect faces using RetinaFace
    """
    detections = RetinaFace.detect_faces(image_path)
    faces = []

    if isinstance(detections, dict):
        for key in detections:
            facial_area = detections[key]["facial_area"]
            faces.append(facial_area)

    return faces


def detect_persons_yolo(frame):
    """
    Detect persons in CCTV frame
    """
    results = yolo_model(frame, conf=0.4)
    boxes = []

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            if cls == 0:  # person class
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                boxes.append((x1, y1, x2, y2))

    return boxes
