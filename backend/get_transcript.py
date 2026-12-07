from database import SessionLocal
from transcript_models import Transcript, TranscriptSegment

def get_transcript(lecture_id):
    db = SessionLocal()

    try:
        transcript = db.query(Transcript).filter(
            Transcript.lecture_id == lecture_id
        ).order_by(Transcript.id.desc()).first()

        if not transcript:
            return None

        segments = db.query(TranscriptSegment).filter(
            TranscriptSegment.transcript_id == transcript.id
        ).order_by(TranscriptSegment.start_time).all()

        return {
            "transcript_id": transcript.id,
            "lecture_id": transcript.lecture_id,
            "language": transcript.language,
            "language_probability": transcript.language_probability,
            "segments": [
                {
                    "start": segment.start_time,
                    "end": segment.end_time,
                    "text": segment.text
                }
                for segment in segments
            ]
        }

    finally:
        db.close()