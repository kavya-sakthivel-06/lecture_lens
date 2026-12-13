
import cv2

def detect_slide_changes(frames, threshold=0.95):
    changes = []
    previous_frame = None

    for frame in frames:

        # Read video frame
        current_frame = cv2.imread(frame["frame_path"])

        if current_frame is None:
            continue

        # Extract only the whiteboard region
        whiteboard = current_frame[46:308, 8:466]

        # Convert to grayscale
        current_gray = cv2.cvtColor(
            whiteboard,
            cv2.COLOR_BGR2GRAY
        )

        # First frame is always recorded
        if previous_frame is None:
            changes.append({
                "timestamp": frame["timestamp"],
                "frame_path": frame["frame_path"],
                "similarity": None,
                "change_detected": True
            })

            previous_frame = current_gray
            continue

        # Compare consecutive whiteboard images
        difference = cv2.absdiff(
            previous_frame,
            current_gray
        )

        similarity = 1 - (difference.mean() / 255)
        print(
                f"Timestamp: {frame['timestamp']}s | "
                f"Similarity: {similarity:.4f}"
            )


        if similarity < threshold:
            changes.append({
                "timestamp": frame["timestamp"],
                "frame_path": frame["frame_path"],
                "similarity": round(float(similarity), 4),
                "change_detected": True
            })

        previous_frame = current_gray

    return changes
