import cv2
import os

def extract_frames(video_path, out_dir):
    cap = cv2.VideoCapture(video_path)
    count = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if count % 30 == 0:
            cv2.imwrite(f"{out_dir}/frame_{count}.jpg", frame)
        count += 1
