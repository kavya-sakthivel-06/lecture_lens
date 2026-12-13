import cv2
from pathlib import Path


def detect_slide_changes(frames, threshold=0.90):

    changes = []

    previous_frame = None

    for frame in frames:

        # Read the current image
        current_frame = cv2.imread(frame["frame_path"])

        if current_frame is None:
            continue

        # Resize images for faster comparison
        current_frame = cv2.resize(
            current_frame,
            (640, 360)
        )

        # Convert to grayscale
        current_gray = cv2.cvtColor(
            current_frame,
            cv2.COLOR_BGR2GRAY
        )

        # First frame is always a reference point
        if previous_frame is None:
            changes.append({
                "timestamp": frame["timestamp"],
                "frame_path": frame["frame_path"],
                "similarity": None,
                "change_detected": True
            })

            previous_frame = current_gray
            continue

        # Compare consecutive frames
        difference = cv2.absdiff(
            previous_frame,
            current_gray
        )

        # Calculate visual similarity
        similarity = 1 - (
            difference.mean() / 255
        )

        # Detect major visual changes
        if similarity < threshold:

            changes.append({
                "timestamp": frame["timestamp"],
                "frame_path": frame["frame_path"],
                "similarity": round(float(similarity), 4),
                "change_detected": True
            })

        previous_frame = current_gray

    return changes