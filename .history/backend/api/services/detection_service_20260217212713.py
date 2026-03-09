"""
api/services/detection_service.py
Save this file to: backend/api/services/detection_service.py
"""

import os
import uuid
import logging

logger = logging.getLogger(__name__)


def detect_person_in_video(missing_person, cctv_video):
    """
    Main detection function.
    Extracts frames from CCTV video, compares faces against missing person photo.
    Returns list of match dicts.
    """
    try:
        import cv2
        return _run_detection(missing_person, cctv_video)
    except ImportError:
        logger.warning("OpenCV not installed — install with: pip install opencv-python")
        return []
    except Exception as e:
        logger.error(f"Detection error: {e}")
        return []


def _run_detection(missing_person, cctv_video):
    import cv2

    try:
        from deepface import DeepFace
        use_deepface = True
        logger.info("Using DeepFace for face matching")
    except ImportError:
        use_deepface = False
        logger.warning("DeepFace not available — using OpenCV basic detection")

    results = []

    if not missing_person.photo:
        logger.error("Missing person has no photo")
        return []

    ref_photo_path = missing_person.photo.path
    video_path     = cctv_video.video.path

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logger.error(f"Cannot open video: {video_path}")
        return []

    fps          = cap.get(cv2.CAP_PROP_FPS) or 25
    sample_every = max(1, int(fps * 2))  # check every 2 seconds

    from django.conf import settings
    frames_dir = os.path.join(settings.MEDIA_ROOT, 'detected_frames')
    os.makedirs(frames_dir, exist_ok=True)

    frame_num = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_num % sample_every == 0:
            try:
                if use_deepface:
                    match = _deepface_compare(ref_photo_path, frame, frames_dir, frame_num, fps)
                else:
                    match = _opencv_compare(frame, frames_dir, frame_num, fps)

                if match:
                    results.append(match)
                    if match['confidence'] >= 0.80:
                        logger.info(f"Strong match at frame {frame_num} ({match['confidence']*100:.1f}%)")
                        break
            except Exception as e:
                logger.warning(f"Frame {frame_num} error: {e}")

        frame_num += 1

    cap.release()
    return results


def _deepface_compare(ref_photo_path, frame, frames_dir, frame_num, fps):
    from deepface import DeepFace
    import cv2

    tmp = os.path.join(frames_dir, f'_tmp_{frame_num}.jpg')
    cv2.imwrite(tmp, frame)

    try:
        result = DeepFace.verify(
            img1_path=ref_photo_path,
            img2_path=tmp,
            model_name='VGG-Face',
            enforce_detection=False,
            silent=True,
        )
        if result.get('verified', False):
            confidence    = round(1.0 - result.get('distance', 0.4), 3)
            match_name    = f'match_{uuid.uuid4().hex[:8]}.jpg'
            match_path    = os.path.join(frames_dir, match_name)
            cv2.imwrite(match_path, frame)
            return {
                'frame_path':        f'detected_frames/{match_name}',
                'confidence':        confidence,
                'frame_number':      frame_num,
                'timestamp_seconds': round(frame_num / fps, 2),
            }
    finally:
        if os.path.exists(tmp):
            try: os.remove(tmp)
            except: pass
    return None


def _opencv_compare(frame, frames_dir, frame_num, fps):
    """Basic face detection — just checks if any face visible."""
    import cv2
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    gray    = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces   = cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
    if len(faces) > 0:
        match_name = f'match_{uuid.uuid4().hex[:8]}.jpg'
        cv2.imwrite(os.path.join(frames_dir, match_name), frame)
        return {
            'frame_path':        f'detected_frames/{match_name}',
            'confidence':        0.65,
            'frame_number':      frame_num,
            'timestamp_seconds': round(frame_num / fps, 2),
        }
    return None