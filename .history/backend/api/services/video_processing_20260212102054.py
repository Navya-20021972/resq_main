import cv2
import os

def extract_frames(video_path, output_dir, interval=30):
    """
    Extract frames every N frames
    """
    os.makedirs(output_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)

    frame_count = 0
    saved = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count % interval == 0:
            frame_path = os.path.join(
                output_dir, f"frame_{frame_count}.jpg"
            )
            cv2.imwrite(frame_path, frame)
            saved.append(frame_path)

        frame_count += 1

    cap.release()
    return saved
