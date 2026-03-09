from ultralytics import YOLO
import cv2
import os

model = YOLO("yolov8n.pt")  # lightweight & fast

def detect_faces(image_path, output_dir):
    os.makedirs(output_dir, exist_ok=True)

    results = model(image_path)
    img = cv2.imread(image_path)

    faces = []
    for r in results:
        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            face = img[y1:y2, x1:x2]

            if face.size > 0:
                face_path = os.path.join(output_dir, f"face_{len(faces)}.jpg")
                cv2.imwrite(face_path, face)
                faces.append(face_path)

    return faces
# backend/api/ai/detect.py
# This is a stub - integrate with your actual YOLO implementation

def detect_persons_in_video(frame):
    """
    Detect persons in a video frame using YOLO
    
    Args:
        frame: numpy array representing the video frame
        
    Returns:
        list of dict with 'crop', 'confidence', 'bbox'
    """
    # TODO: Implement actual YOLO detection
    # from ultralytics import YOLO
    # model = YOLO('yolov8n.pt')
    # results = model(frame, classes=[0])
    # ...
    
    return []