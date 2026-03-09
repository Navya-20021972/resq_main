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
