"""
Extract ALL frames from suspected fall period to find exact fall frames.
"""

import cv2
import os

video_path = r"tests\fixtures\videos\1.mp4"

# Open video
cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)

print(f"Video: {video_path}")
print(f"FPS: {fps}")
print()

# Extract frames from 2.0s to 5.0s (frames 60-150)
# This should definitely include the fall
start_frame = 60
end_frame = 150

print(f"Extracting frames {start_frame} to {end_frame}...")
print(f"(Every frame from {start_frame/fps:.2f}s to {end_frame/fps:.2f}s)")
print()

os.makedirs("fall_frames_all", exist_ok=True)

for frame_num in range(start_frame, end_frame + 1):
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
    ret, frame = cap.read()
    
    if ret:
        time_sec = frame_num / fps
        filename = f"fall_frames_all/frame_{frame_num:03d}_time_{time_sec:.2f}s.jpg"
        cv2.imwrite(filename, frame)
        
        if frame_num % 10 == 0:
            print(f"✅ Extracted frame {frame_num} ({time_sec:.2f}s)")

cap.release()

print()
print("=" * 70)
print(f"✅ Extracted {end_frame - start_frame + 1} frames")
print(f"📂 Location: fall_frames_all/")
print()
print("PLEASE CHECK THESE FRAMES TO FIND:")
print("  1. Frame where person STARTS falling")
print("  2. Frame where person is MID-FALL")
print("  3. Frame where person HITS ground")
print("  4. Frame where person is ON GROUND")
print()
print("Then provide me with those exact frame numbers!")
print("=" * 70)
