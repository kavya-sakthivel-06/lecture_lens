
from transcription import transcribe_audio
from pathlib import Path

# Find the uploaded audio file
uploads_folder = Path("uploads")

audio_files = list(uploads_folder.glob("*.mp3"))

if not audio_files:
    print("No MP3 files found in uploads folder.")

else:
    audio_path = audio_files[0]

    print("Transcribing:", audio_path.name)
    print("Please wait...")

    result = transcribe_audio(str(audio_path))

    print("\nDetected language:", result["language"])
    print("\nTRANSCRIPT\n")

    for segment in result["segments"]:
        print(
            f"[{segment['start']}s - {segment['end']}s] "
            f"{segment['text']}"
        )
