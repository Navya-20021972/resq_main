# backend/api/ai/detect.py
from ultralytics import YOLO
import cv2

def detect_persons_in_video(frame):
    """Detect persons in a video frame using YOLO"""
    model = YOLO('yolov8n.pt')
    results = model(frame, classes=[0])  # class 0 is 'person'
    
    detected_persons = []
    for result in results:
        boxes = result.boxes
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            confidence = float(box.conf[0])
            
            person_crop = frame[y1:y2, x1:x2]
            
            detected_persons.append({
                'crop': person_crop,
                'confidence': confidence,
                'bbox': (x1, y1, x2, y2)
            })
    
    return detected_persons