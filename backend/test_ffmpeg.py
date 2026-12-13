from ffmpeg_utils import extract_audio
from pathlib import Path

recording_path = input("Enter your lecture recording path: ")

output_path = Path("uploads/processed/lecture_audio.wav")

try:
    result = extract_audio(
        recording_path,
        output_path
    )

    print("\nAudio extraction successful!")
    print("Saved audio:", result)

except Exception as e:
    print("\nAudio extraction failed!")
    print(e)