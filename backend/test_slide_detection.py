from ffmpeg_utils import extract_video_frames
from slide_detection import detect_slide_changes


video_path = input("Enter lecture recording path: ")

# Extract frames
frames = extract_video_frames(
    video_path,
    "uploads/processed/frames",
    interval=5
)

# Detect visual changes
changes = detect_slide_changes(
    frames,
    threshold=0.95
)

print("\nSlide change detection completed!")

for change in changes:
    print(
        f"Timestamp: {change['timestamp']} seconds | "
        f"Similarity: {change['similarity']} | "
        f"Changed: {change['change_detected']}"
    )

print("\nTotal frames:", len(frames))
print("Detected visual changes:", len(changes))