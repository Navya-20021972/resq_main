import cv2
import os
from django.conf import settings
from .face_detection import detect_faces_and_people
from .face_recognition import compare_faces
from api.models import Detection

def process_cctv_video(cctv_video, missing_person):
    video_path = cctv_video.video.path
    cap = cv2.VideoCapture(video_path)

    frame_number = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_number += 1

        # Process every 10th frame (performance)
        if frame_number % 10 != 0:
            continue

        detections = detect_faces_and_people(frame)

        for (x1, y1, x2, y2, conf) in detections:
            face_crop = frame[y1:y2, x1:x2]

            if face_crop.size == 0:
                continue

            detected_path = os.path.join(
                settings.MEDIA_ROOT,
                "detected_faces",
                f"{missing_person.reference_id}_{frame_number}.jpg"
            )

            cv2.imwrite(detected_path, face_crop)

            confidence = compare_faces(
                missing_person.photo.path,
                detected_path
            )

            if confidence > 70:
                Detection.objects.create(
                    missing_person=missing_person,
                    cctv_video=cctv_video,
                    detected_face=f"detected_faces/{os.path.basename(detected_path)}",
                    confidence_score=confidence,
                    frame_number=frame_number,
                    timestamp=cctv_video.uploaded_at,
                    location=cctv_video.location,
                    latitude=cctv_video.latitude,
                    longitude=cctv_video.longitude
                )

                missing_person.status = "Detected"
                missing_person.save()

    cap.release()
    cctv_video.processed = True
    cctv_video.save()
