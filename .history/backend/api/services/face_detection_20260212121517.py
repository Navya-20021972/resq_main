import os
import cv2
from django.conf import settings


def detect_faces_from_frames(missing_person, cctv_video):
    """
    Detect faces from extracted frames
    Save cropped faces to media/detected_faces/
    """

    # 🚨 YOLO IMPORT INSIDE FUNCTION (VERY IMPORTANT)
    from ultralytics import YOLO

    frames_dir = os.path.join(
        settings.MEDIA_ROOT,
        "cctv_videos",
        "frames",
        str(cctv_video.id)
    )

    if not os.path.exists(frames_dir):
        raise RuntimeError("Frames not found. Run frame extraction first.")

    model = YOLO("yolov8n-face.pt")  # lightweight face model

    detections = []

    for frame_name in os.listdir(frames_dir):
        frame_path = os.path.join(frames_dir, frame_name)
        image = cv2.imread(frame_path)

        if image is None:
            continue

        results = model(image, conf=0.4)

        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                confidence = float(box.conf[0])

                face_crop = image[y1:y2, x1:x2]
                if face_crop.size == 0:
                    continue

                filename = f"{missing_person.id}_{frame_name}"
                save_path = os.path.join(
                    settings.MEDIA_ROOT,
                    "detected_faces",
                    filename
                )

                cv2.imwrite(save_path, face_crop)

                detections.append({
                    "image_path": f"detected_faces/{filename}",
                    "confidence": confidence,
                    "frame": frame_name
                })

    return detections
