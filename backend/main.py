
from fastapi import (
    FastAPI, Depends, HTTPException,
    UploadFile, File, Form
)
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uuid

from slide_models import SlideDeck, SlidePage
from database import SessionLocal
from models import Lecture
from schemas import LectureCreate
from transcription import transcribe_audio
from save_transcript import save_transcript
from get_transcript import get_transcript

# Slide extraction imports
from extract_slides import extract_slides
from save_slides import save_slides


app = FastAPI(
    title="LectureLens API",
    description="Backend for an AI-powered real-time lecture companion",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

SLIDES_DIR = UPLOAD_DIR / "slides"
SLIDES_DIR.mkdir(parents=True, exist_ok=True)
app.mount(
    "/slide-images",
    StaticFiles(directory=str(SLIDES_DIR)),
    name="slide-images"
)

ALLOWED_EXTENSIONS = {
    ".mp3", ".wav", ".m4a",
    ".mp4", ".mov", ".webm"
}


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


# CREATE LECTURE
@app.post("/lectures")
async def create_lecture(
    lecture_data: LectureCreate,
    db: Session = Depends(get_db)
):
    new_lecture = Lecture(
        title=lecture_data.title,
        original_filename=lecture_data.original_filename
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


# GET ALL LECTURES
@app.get("/lectures")
async def get_lectures(db: Session = Depends(get_db)):
    return db.query(Lecture).all()


# GET ONE LECTURE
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


# UPLOAD LECTURE AUDIO/VIDEO
@app.post("/lectures/upload")
async def upload_lecture(
    title: str = Form(...),
    lecture_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    original_filename = lecture_file.filename or "lecture"
    file_extension = Path(original_filename).suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    unique_filename = f"{uuid.uuid4().hex}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename

    try:
        with open(file_path, "wb") as buffer:
            while chunk := await lecture_file.read(1024 * 1024):
                buffer.write(chunk)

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


# TRANSCRIBE LECTURE
@app.post("/lectures/{lecture_id}/transcribe")
async def transcribe_lecture(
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

    result = transcribe_audio(str(audio_path))

    transcript_id = save_transcript(
        lecture_id,
        result
    )

    return {
        "message": "Transcription completed successfully",
        "lecture_id": lecture_id,
        "transcript_id": transcript_id,
        "language": result["language"],
        "segments": result["segments"]
    }


# GET SAVED TRANSCRIPT
@app.get("/lectures/{lecture_id}/transcript")
async def get_lecture_transcript(lecture_id: int):

    result = get_transcript(lecture_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Transcript not found for this lecture"
        )

    return result


# UPLOAD SLIDE DECK
@app.post("/lectures/{lecture_id}/slides/upload")
async def upload_slides(
    lecture_id: int,
    slide_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Check whether the lecture exists
    lecture = db.query(Lecture).filter(
        Lecture.id == lecture_id
    ).first()

    if not lecture:
        raise HTTPException(
            status_code=404,
            detail="Lecture not found"
        )

    # Check the uploaded file
    original_filename = slide_file.filename or "slides.pdf"

    if Path(original_filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Generate a unique filename
    unique_filename = f"{uuid.uuid4().hex}.pdf"
    file_path = SLIDES_DIR / unique_filename

    try:
        # Save PDF to the server
        with open(file_path, "wb") as buffer:
            while chunk := await slide_file.read(1024 * 1024):
                buffer.write(chunk)

        # Create database record
        new_deck = SlideDeck(
            lecture_id=lecture_id,
            original_filename=original_filename,
            pdf_path=str(file_path)
        )

        db.add(new_deck)
        db.commit()
        db.refresh(new_deck)

        return {
            "message": "Slide deck uploaded successfully!",
            "deck_id": new_deck.id,
            "lecture_id": lecture_id,
            "filename": original_filename
        }

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save slide deck"
        )

    finally:
        await slide_file.close()


# EXTRACT AND SAVE SLIDES
@app.post("/slide-decks/{deck_id}/extract")
async def extract_lecture_slides(
    deck_id: int,
    db: Session = Depends(get_db)
):
    # Find the uploaded slide deck
    deck = db.query(SlideDeck).filter(
        SlideDeck.id == deck_id
    ).first()

    if not deck:
        raise HTTPException(
            status_code=404,
            detail="Slide deck not found"
        )

    pdf_path = Path(deck.pdf_path)

    if not pdf_path.exists():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found on server"
        )

    # Create a folder for extracted slide images
    output_dir = SLIDES_DIR / "pages" / f"deck_{deck_id}"

    try:
        # Extract text and images
        extracted_slides = extract_slides(
            pdf_path,
            output_dir
        )

        # Save extracted slides to PostgreSQL
        save_slides(
            deck_id,
            extracted_slides
        )

        return {
            "message": "Slides extracted and saved successfully!",
            "deck_id": deck_id,
            "total_slides": len(extracted_slides),
            "slides": extracted_slides
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Slide extraction failed: {str(e)}"
        )
@app.get("/slide-decks/{deck_id}/slides")
async def get_deck_slides(
    deck_id: int,
    db: Session = Depends(get_db)
):
    # Check whether the deck exists
    deck = db.query(SlideDeck).filter(
        SlideDeck.id == deck_id
    ).first()

    if not deck:
        raise HTTPException(
            status_code=404,
            detail="Slide deck not found"
        )

    # Retrieve all pages in order
    slides = db.query(SlidePage).filter(
        SlidePage.deck_id == deck_id
    ).order_by(SlidePage.page_number).all()

    return {
        "deck_id": deck_id,
        "lecture_id": deck.lecture_id,
        "filename": deck.original_filename,
        "total_slides": len(slides),
        "slides": [
            {
                "page_number": slide.page_number,
                "text_content": slide.text_content,
                "image_path": slide.image_path
            }
            for slide in slides
        ]
    }