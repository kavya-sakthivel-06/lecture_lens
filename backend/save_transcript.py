
from database import SessionLocal

import models
import transcript_models

from transcript_models import Transcript, TranscriptSegment


def save_transcript(lecture_id, transcription_result):

    db = SessionLocal()

    try:
        # Create the main transcript record
        transcript = Transcript(
            lecture_id=lecture_id,
            language=transcription_result["language"],
            language_probability=transcription_result[
                "language_probability"
            ]
        )

        db.add(transcript)
        db.flush()

        # Save each timestamped segment
        for segment in transcription_result["segments"]:

            transcript_segment = TranscriptSegment(
                transcript_id=transcript.id,
                start_time=segment["start"],
                end_time=segment["end"],
                text=segment["text"]
            )

            db.add(transcript_segment)

        db.commit()

        print("Transcript saved successfully!")
        return transcript.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
