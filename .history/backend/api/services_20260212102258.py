import os
from django.conf import settings
from .models import MissingPerson, CCTVVideo, Detection
from .ai.video_processing import extract_frames
from .ai.face_recognition import compare_faces
from .ai.geofencing import build_location

def run_detection(missing_person_id):
    person = MissingPerson.objects.get(id=missing_person_id)
    cctv_videos = CCTVVideo.objects.filter(processed=False)

    best_match = None
    best_score = 1.0

    for cctv in cctv_videos:
        frames = extract_frames(
            cctv.video.path,
            os.path.join(settings.MEDIA_ROOT, "frames")
        )

        for frame in frames:
            verified, distance = compare_faces(
                person.photo.path,
                frame
            )

            if verified and distance < best_score:
                best_score = distance
                best_match = (frame, cctv)

        cctv.processed = True
        cctv.save()

    if best_match:
        frame, cctv = best_match
        loc = build_location(cctv)

        Detection.objects.create(
            missing_person=person,
            cctv_video=cctv,
            detected_face=frame.replace(settings.MEDIA_ROOT + "/", ""),
            confidence_score=round((1 - best_score) * 100, 2),
            frame_number=0,
            timestamp=cctv.uploaded_at,
            location=loc["location"],
            latitude=loc["latitude"],
            longitude=loc["longitude"]
        )

        person.status = "Detected"
        person.save()
        return True

    person.status = "Not Found Yet"
    person.save()
    return False
path("admin/detect/<int:person_id>/", trigger_detection),
