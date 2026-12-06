
from pathlib import Path

from transcription import transcribe_audio
from save_transcript import save_transcript

# Lecture ID of our uploaded Machine Learning lecture
lecture_id = 2

# Locate the uploaded MP3
uploads_folder = Path("uploads")
audio_files = list(uploads_folder.glob("*.mp3"))

if not audio_files:
    print("No MP3 files found!")
else:
    audio_path = audio_files[0]

    print("Audio:", audio_path.name)
    print("Starting transcription...")

    # Step 1: Convert speech into timestamped text
    result = transcribe_audio(str(audio_path))

    print("Transcription completed!")

    # Step 2: Save transcript and segments in PostgreSQL
    transcript_id = save_transcript(lecture_id, result)

    print("Transcript ID:", transcript_id)
