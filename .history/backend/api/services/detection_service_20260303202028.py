"""
api/services/detection_service.py

Face detection service using DeepFace.
Compares a missing person's photo against frames extracted from CCTV videos.

Install dependencies:
    pip install deepface opencv-python-headless tf-keras
"""

import os
import cv2
import logging

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────

# How many frames to check per second of video
# Lower = faster but less accurate | Higher = slower but more thorough
FRAMES_PER_SECOND = 1

# Minimum confidence % to count as a match
CONFIDENCE_THRESHOLD = 60

# DeepFace model options: "VGG-Face", "Facenet", "Facenet512", "ArcFace"
# Facenet512 = most accurate | VGG-Face = fastest
DETECTION_MODEL = "Facenet512"

# Where matched frame images are saved (inside Django MEDIA_ROOT)
FRAMES_OUTPUT_DIR = "detected_faces"


# ─────────────────────────────────────────────────────────────
# MAIN FUNCTION  (called from views.py)
# ─────────────────────────────────────────────────────────────

def detect_person_in_video(missing_person, cctv_video):
    """
    Compare missing_person.photo against frames extracted from cctv_video.video.

    Args:
        missing_person : MissingPerson model instance
        cctv_video     : CCTVVideo model instance

    Returns:
        list of dicts [{
            "frame_number":      int,
            "timestamp_seconds": float,
            "confidence":        float (0-100),
            "frame_path":        str  (relative to MEDIA_ROOT),
        }]
    """
    matches = []

    # ── Validate inputs ───────────────────────────────────────
    if not missing_person.photo:
        logger.warning(f"[Detection] No photo for {missing_person.name}")
        return matches

    if not cctv_video.video:
        logger.warning(f"[Detection] No video for CCTV {cctv_video.id}")
        return matches

    person_photo_path = missing_person.photo.path
    video_path        = cctv_video.video.path

    if not os.path.exists(person_photo_path):
        logger.error(f"[Detection] Photo file not found: {person_photo_path}")
        return matches

    if not os.path.exists(video_path):
        logger.error(f"[Detection] Video file not found: {video_path}")
        return matches

    # ── Check DeepFace is installed ───────────────────────────
    try:
        from deepface import DeepFace
    except ImportError:
        logger.error("[Detection] DeepFace not installed. Run: pip install deepface tf-keras")
        return matches

    logger.info(f"[Detection] Starting: {missing_person.name} vs {cctv_video.location}")

    # ── Open video ────────────────────────────────────────────
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logger.error(f"[Detection] Cannot open video: {video_path}")
        return matches

    fps          = cap.get(cv2.CAP_PROP_FPS) or 25
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_step   = max(1, int(fps / FRAMES_PER_SECOND))

    logger.info(
        f"[Detection] {total_frames} frames @ {fps:.1f}fps "
        f"— checking every {frame_step} frames"
    )

    # ── Prepare output folder ─────────────────────────────────
    from django.conf import settings
    output_dir = os.path.join(settings.MEDIA_ROOT, FRAMES_OUTPUT_DIR)
    os.makedirs(output_dir, exist_ok=True)

    temp_frame_path = os.path.join(output_dir, f"_temp_{cctv_video.id}.jpg")
    frame_number    = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_number += 1

        # Skip frames based on step size
        if frame_number % frame_step != 0:
            continue

        timestamp_seconds = frame_number / fps

        try:
            # Save frame temporarily for DeepFace to read
            cv2.imwrite(temp_frame_path, frame)

            # ── Run DeepFace verification ─────────────────────
            result = DeepFace.verify(
                img1_path         = person_photo_path,
                img2_path         = temp_frame_path,
                model_name        = DETECTION_MODEL,
                distance_metric   = "cosine",
                enforce_detection = False,  # Don't crash if no face detected
            )

            is_match   = result.get("verified", False)
            distance   = result.get("distance", 1.0)

            # Convert cosine distance to confidence score (0–100)
            confidence = max(0.0, min(100.0, (1.0 - distance) * 100.0))

            if is_match and confidence >= CONFIDENCE_THRESHOLD:
                logger.info(
                    f"[Detection] MATCH — frame {frame_number} "
                    f"({timestamp_seconds:.1f}s) confidence {confidence:.1f}%"
                )

                # Save matched frame permanently
                frame_filename = (
                    f"match_{missing_person.reference_id}"
                    f"_{cctv_video.id}_{frame_number}.jpg"
                )
                frame_save_path = os.path.join(output_dir, frame_filename)
                frame_relative  = os.path.join(FRAMES_OUTPUT_DIR, frame_filename)

                cv2.imwrite(frame_save_path, frame)

                matches.append({
                    "frame_number":      frame_number,
                    "timestamp_seconds": timestamp_seconds,
                    "confidence":        round(confidence, 2),
                    "frame_path":        frame_relative,
                })

        except Exception as e:
            # DeepFace raises if no face found in frame — normal, just skip
            logger.debug(f"[Detection] Frame {frame_number} skipped: {e}")
            continue

        finally:
            # Always clean up temp file
            if os.path.exists(temp_frame_path):
                try:
                    os.remove(temp_frame_path)
                except Exception:
                    pass

    cap.release()

    logger.info(
        f"[Detection] Done — {missing_person.name}: "
        f"{len(matches)} match(es) in {cctv_video.location}"
    )

    return matches


# ─────────────────────────────────────────────────────────────
# BACKWARD COMPAT WRAPPER  (used by original run_face_detection view)
# ─────────────────────────────────────────────────────────────

def detect_faces_from_frames(missing_person, cctv_video):
    """
    Wrapper for the original run_face_detection endpoint.
    Returns list of { image_path, confidence }
    """
    results   = detect_person_in_video(missing_person, cctv_video)
    formatted = [
        {
            "image_path": r.get("frame_path", ""),
            "confidence": r.get("confidence", 0),
        }
        for r in results
    ]
    return formatted


# ─────────────────────────────────────────────────────────────
# SINGLE IMAGE COMPARISON  (for live RTSP / per-camera checks)
# ─────────────────────────────────────────────────────────────

def compare_face_with_frame(person_photo_path: str, frame_image_path: str) -> dict:
    """
    One-shot comparison between a person photo and a single saved frame.
    Used for live RTSP stream checks in admin_run_detection (Style A).

    Returns:
        { "match_found": bool, "confidence": float }
    """
    try:
        from deepface import DeepFace

        if not os.path.exists(person_photo_path):
            return {"match_found": False, "confidence": 0.0}
        if not os.path.exists(frame_image_path):
            return {"match_found": False, "confidence": 0.0}

        result     = DeepFace.verify(
            img1_path         = person_photo_path,
            img2_path         = frame_image_path,
            model_name        = DETECTION_MODEL,
            distance_metric   = "cosine",
            enforce_detection = False,
        )

        is_match   = result.get("verified", False)
        distance   = result.get("distance", 1.0)
        confidence = max(0.0, min(100.0, (1.0 - distance) * 100.0))

        return {
            "match_found": is_match and confidence >= CONFIDENCE_THRESHOLD,
            "confidence":  round(confidence, 2),
        }

    except ImportError:
        logger.error("[Detection] DeepFace not installed.")
        return {"match_found": False, "confidence": 0.0}
    except Exception as e:
        logger.error(f"[Detection] compare_face_with_frame error: {e}")
        return {"match_found": False, "confidence": 0.0}


# ─────────────────────────────────────────────────────────────
# RTSP FRAME CAPTURE  (grab one frame from a live camera)
# ─────────────────────────────────────────────────────────────

def capture_rtsp_frame(rtsp_url: str, save_path: str) -> bool:
    """
    Capture one frame from an RTSP/live stream and save to save_path.
    Returns True if successful.

    Example usage in views.py:
        ok = capture_rtsp_frame("rtsp://192.168.1.10:554/stream", "/tmp/frame.jpg")
        if ok:
            result = compare_face_with_frame(photo_path, "/tmp/frame.jpg")
    """
    try:
        cap = cv2.VideoCapture(rtsp_url)
        if not cap.isOpened():
            logger.error(f"[RTSP] Cannot connect: {rtsp_url}")
            return False

        ret, frame = cap.read()
        cap.release()

        if ret and frame is not None:
            cv2.imwrite(save_path, frame)
            logger.info(f"[RTSP] Frame captured from {rtsp_url}")
            return True

        return False

    except Exception as e:
        logger.error(f"[RTSP] Capture error: {e}")
        return False