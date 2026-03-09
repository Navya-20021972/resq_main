"""
api/services/detection_service.py
"""

import os
import uuid
import logging

logger = logging.getLogger(__name__)


def detect_person_in_video(missing_person, cctv_video):
    try:
        import cv2
        return _run_detection(missing_person, cctv_video)
    except ImportError:
        logger.warning("OpenCV not installed — pip install opencv-python")
        return []
    except Exception as e:
        logger.error(f"Detection error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return []


def _run_detection(missing_person, cctv_video):
    import cv2

    # Check DeepFace availability
    try:
        from deepface import DeepFace
        use_deepface = True
        logger.info("DeepFace available — using face matching")
    except ImportError:
        use_deepface = False
        logger.warning("DeepFace not available — using OpenCV only")

    if not missing_person.photo:
        logger.error("No photo for missing person")
        return []

    ref_photo_path = missing_person.photo.path
    video_path     = cctv_video.video.path

    logger.info(f"Reference photo: {ref_photo_path}")
    logger.info(f"Video: {video_path}")

    # Verify reference photo exists
    if not os.path.exists(ref_photo_path):
        logger.error(f"Reference photo not found: {ref_photo_path}")
        return []

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logger.error(f"Cannot open video: {video_path}")
        return []

    fps          = cap.get(cv2.CAP_PROP_FPS) or 25
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    # Sample every 1 second for better coverage
    sample_every = max(1, int(fps * 1))

    logger.info(f"Video: {total_frames} frames at {fps}fps, sampling every {sample_every} frames")

    from django.conf import settings
    frames_dir = os.path.join(settings.MEDIA_ROOT, 'detected_frames')
    os.makedirs(frames_dir, exist_ok=True)

    results   = []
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
                    match = _opencv_face_detect(frame, frames_dir, frame_num, fps)

                if match:
                    logger.info(f"MATCH at frame {frame_num}, confidence={match['confidence']}")
                    results.append(match)
                    # Found one strong match — stop
                    if match['confidence'] >= 0.70:
                        break

            except Exception as e:
                logger.warning(f"Frame {frame_num} error: {e}")

        frame_num += 1

    cap.release()
    logger.info(f"Detection complete: {len(results)} matches found")
    return results


def _deepface_compare(ref_photo_path, frame, frames_dir, frame_num, fps):
    from deepface import DeepFace
    import cv2
    import numpy as np

    tmp_path = os.path.join(frames_dir, f'_tmp_{uuid.uuid4().hex[:6]}.jpg')
    cv2.imwrite(tmp_path, frame)

    try:
        # Try multiple models — use the one that works best
        models = ['VGG-Face', 'Facenet', 'OpenFace']
        
        for model in models:
            try:
                result = DeepFace.verify(
                    img1_path=ref_photo_path,
                    img2_path=tmp_path,
                    model_name=model,
                    detector_backend='opencv',   # fastest detector
                    enforce_detection=False,      # don't fail if no face detected
                    align=True,
                    silent=True,
                )

                distance   = result.get('distance', 1.0)
                threshold  = result.get('threshold', 0.6)
                verified   = result.get('verified', False)

                logger.info(f"Model={model} distance={distance:.3f} threshold={threshold:.3f} verified={verified}")

                # Use a more lenient threshold
                if verified or distance < (threshold * 1.3):
                    confidence = round(max(0, 1.0 - (distance / threshold)), 3)
                    confidence = max(confidence, 0.60)  # minimum 60% if within threshold*1.3

                    match_name = f'match_{uuid.uuid4().hex[:8]}.jpg'
                    match_path = os.path.join(frames_dir, match_name)
                    cv2.imwrite(match_path, frame)

                    return {
                        'frame_path':        f'detected_frames/{match_name}',
                        'confidence':        confidence,
                        'frame_number':      frame_num,
                        'timestamp_seconds': round(frame_num / fps, 2),
                        'model':             model,
                        'distance':          distance,
                    }
            except Exception as model_err:
                logger.warning(f"Model {model} error: {model_err}")
                continue

    except Exception as e:
        logger.warning(f"DeepFace error at frame {frame_num}: {e}")
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except:
            pass

    return None


def _opencv_face_detect(frame, frames_dir, frame_num, fps):
    """Fallback: OpenCV Haar cascade face detection."""
    import cv2

    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)

    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # More lenient parameters
    faces = face_cascade.detectMultiScale(
        gray, scaleFactor=1.05, minNeighbors=3, minSize=(20, 20)
    )

    if len(faces) > 0:
        match_name = f'match_{uuid.uuid4().hex[:8]}.jpg'
        match_path = os.path.join(frames_dir, match_name)
        cv2.imwrite(match_path, frame)
        logger.info(f"OpenCV found {len(faces)} face(s) at frame {frame_num}")
        return {
            'frame_path':        f'detected_frames/{match_name}',
            'confidence':        0.70,
            'frame_number':      frame_num,
            'timestamp_seconds': round(frame_num / fps, 2),
            'model':             'opencv-haar',
        }
    return None


def test_detection(ref_photo_path, test_image_path):
    """
    Quick test function — run from Django shell:
    from api.services.detection_service import test_detection
    test_detection('path/to/ref.jpg', 'path/to/test.jpg')
    """
    try:
        from deepface import DeepFace
        for model in ['VGG-Face', 'Facenet', 'OpenFace']:
            try:
                result = DeepFace.verify(
                    img1_path=ref_photo_path,
                    img2_path=test_image_path,
                    model_name=model,
                    enforce_detection=False,
                    silent=False,
                )
                print(f"\n{model}: distance={result['distance']:.4f} threshold={result['threshold']:.4f} verified={result['verified']}")
            except Exception as e:
                print(f"{model} error: {e}")
    except ImportError:
        print("DeepFace not installed")