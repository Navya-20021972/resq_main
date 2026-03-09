import cv2
import os

def extract_frames(video_path, output_dir, fps=1):
    os.makedirs(output_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    video_fps = int(cap.get(cv2.CAP_PROP_FPS))
    frame_interval = max(video_fps // fps, 1)

    frame_count = 0
    saved = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count % frame_interval == 0:
            frame_path = os.path.join(output_dir, f"frame_{saved}.jpg")
            cv2.imwrite(frame_path, frame)
            saved += 1

        frame_count += 1

    cap.release()
    return saved
# backend/api/ai/video_to_frames.py
# This is a stub - integrate with your actual video processing

def extract_frames_from_video(video_path, frame_skip=60):
    """
    Extract frames from video
    
    Args:
        video_path: path to video file
        frame_skip: process every Nth frame
        
    Returns:
        list of dict with 'frame', 'frame_number', 'timestamp'
    """
    # TODO: Implement actual video processing
    # import cv2
    # cap = cv2.VideoCapture(video_path)
    # fps = cap.get(cv2.CAP_PROP_FPS)
    # ...
    
    return []