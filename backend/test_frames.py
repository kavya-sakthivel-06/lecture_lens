from ffmpeg_utils import extract_video_frames

video_path = input("Enter your lecture recording path: ")

frames = extract_video_frames(
    video_path,
    "uploads/processed/frames",
    interval=5
)

print("\nFrame extraction successful!")

for frame in frames:
    print(
        f"Frame {frame['frame_number']} | "
        f"Timestamp: {frame['timestamp']} seconds | "
        f"Path: {frame['frame_path']}"
    )

print("\nTotal frames extracted:", len(frames))