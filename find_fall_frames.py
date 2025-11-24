"""
Find the EXACT frames where person is falling in video 1.mp4.
This will help us identify the correct frames to capture.
"""

import cv2

video_path = r"tests\fixtures\videos\1.mp4"

# Open video
cap = cv2.VideoCapture(video_path)
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print(f"Video: {video_path}")
print(f"FPS: {fps}")
print(f"Total Frames: {total_frames}")
print(f"Duration: {total_frames/fps:.2f} seconds")
print()

# Let's check frames around the suspected fall time (2.5-4.0 seconds)
# That's frames 75-120 at 30 FPS
start_frame = 75
end_frame = 120

print(f"Checking frames {start_frame} to {end_frame}...")
print(f"(Time: {start_frame/fps:.2f}s to {end_frame/fps:.2f}s)")
print()
print("Saving sample frames to check visually...")
print()

# Save every 5th frame to check
for frame_num in range(start_frame, end_frame, 5):
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
    ret, frame = cap.read()
    
    if ret:
        time_sec = frame_num / fps
        filename = f"frame_check/frame_{frame_num:03d}_time_{time_sec:.2f}s.jpg"
        
        # Create directory if needed
        import os
        os.makedirs("frame_check", exist_ok=True)
        
        cv2.imwrite(filename, frame)
        print(f"✅ Saved: {filename}")

cap.release()

print()
print("=" * 70)
print("NEXT STEPS:")
print("=" * 70)
print()
print("1. Check the frames in the 'frame_check' folder")
print("2. Identify which frames show:")
print("   - Person starting to fall")
print("   - Person mid-fall")
print("   - Person hitting ground")
print("   - Person on ground")
print()
print("3. Update the detection_frames list with the correct frame numbers")
print()
