import cv2
from pathlib import Path

frames_dir = Path("uploads/processed/frames")

frames = sorted(frames_dir.glob("frame_*.jpg"))

for frame_path in frames:
    image = cv2.imread(str(frame_path))

    cv2.imshow(frame_path.name, image)

    print("Viewing:", frame_path.name)

    cv2.waitKey(0)
    cv2.destroyAllWindows()