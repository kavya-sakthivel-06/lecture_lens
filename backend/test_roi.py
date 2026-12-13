
import cv2

frame = cv2.imread("uploads/processed/frames/frame_0001.jpg")

if frame is None:
    print("Frame not found!")
else:
    print("Original frame dimensions:", frame.shape)

    whiteboard = frame[46:308, 8:466]

    cv2.imwrite(
        "uploads/processed/whiteboard_preview.jpg",
        whiteboard
    )

    print("Whiteboard extracted!")
    print("Crop dimensions:", whiteboard.shape)
