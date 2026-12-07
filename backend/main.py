from fastapi import UploadFile, File, Form
from pathlib import Path
import uuid
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from get_transcript import get_transcript
from database import SessionLocal
from models import Lecture

from transcription import transcribe_audio
from save_transcript import save_transcript

app = FastAPI(
    title="LectureLens API",
    description="Backend for an AI-powered lecture companion",
    version="1.0.0"
)

# Directory for storing uploaded lecture files
UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {
    ".mp3", ".wav", ".m4a",
    ".mp4", ".mov", ".webm"
}
# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
async def root():
    return {"message": "LectureLens API is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# Create a lecture
@app.post("/lectures")
async def create_lecture(
    title: str,
    original_filename: str,
    db: Session = Depends(get_db)
):
    new_lecture = Lecture(
        title=title,
        original_filename=original_filename
    )

    db.add(new_lecture)
    db.commit()
    db.refresh(new_lecture)

    return {
        "message": "Lecture created successfully",
        "lecture_id": new_lecture.id,
        "title": new_lecture.title,
        "status": new_lecture.status
    }


# Retrieve all lectures
@app.get("/lectures")
async def get_lectures(db: Session = Depends(get_db)):
    lectures = db.query(Lecture).all()

    return lectures


# Retrieve one lecture
@app.get("/lectures/{lecture_id}")
async def get_lecture(
    lecture_id: int,
    db: Session = Depends(get_db)
):
    lecture = db.query(Lecture).filter(
        Lecture.id == lecture_id
    ).first()

    if not lecture:
        raise HTTPException(
            status_code=404,
            detail="Lecture not found"
        )

    return lecture

@app.post("/lectures/upload")
async def upload_lecture(
    title: str = Form(...),
    lecture_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Get the uploaded file extension
    original_filename = lecture_file.filename or "lecture"
    file_extension = Path(original_filename).suffix.lower()

    # Validate file type
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload audio or video files."
        )

    # Generate a unique filename
    unique_filename = f"{uuid.uuid4().hex}{file_extension}"

    file_path = UPLOAD_DIR / unique_filename

    # Save the uploaded file
    try:
        with open(file_path, "wb") as buffer:
            while chunk := await lecture_file.read(1024 * 1024):
                buffer.write(chunk)

        # Create database record
        new_lecture = Lecture(
            title=title,
            original_filename=original_filename,
            file_path=str(file_path),
            status="uploaded"
        )

        db.add(new_lecture)
        db.commit()
        db.refresh(new_lecture)

        return {
            "message": "Lecture file uploaded successfully!",
            "lecture_id": new_lecture.id,
            "title": new_lecture.title,
            "filename": new_lecture.original_filename,
            "status": new_lecture.status
        }

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save lecture file."
        )

    finally:
        await lecture_file.close()


@app.post("/lectures/{lecture_id}/transcribe")
async def transcribe_lecture(
    lecture_id: int,
    db: Session = Depends(get_db)
):
    # 1. Find the lecture
    lecture = db.query(Lecture).filter(
        Lecture.id == lecture_id
    ).first()

    if not lecture:
        raise HTTPException(
            status_code=404,
            detail="Lecture not found"
        )

    # 2. Check whether the audio file exists
    if not lecture.file_path:
        raise HTTPException(
            status_code=400,
            detail="No uploaded audio file found"
        )

    audio_path = Path(lecture.file_path)

    if not audio_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Audio file not found on server"
        )

    # 3. Transcribe audio
    result = transcribe_audio(str(audio_path))

    # 4. Save transcript in PostgreSQL
    transcript_id = save_transcript(
        lecture_id,
        result
    )

    # 5. Return transcript
    return {
        "message": "Transcription completed successfully",
        "lecture_id": lecture_id,
        "transcript_id": transcript_id,
        "language": result["language"],
        "segments": result["segments"]
    }
@app.get("/lectures/{lecture_id}/transcript")
async def get_lecture_transcript(lecture_id: int):

    result = get_transcript(lecture_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Transcript not found for this lecture"
        )

    return result