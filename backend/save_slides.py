from database import SessionLocal
from slide_models import SlidePage


def save_slides(deck_id, extracted_slides):
    db = SessionLocal()

    try:
        # Remove previously extracted pages for this deck
        db.query(SlidePage).filter(
            SlidePage.deck_id == deck_id
        ).delete()

        # Save each extracted slide
        for slide in extracted_slides:
            new_slide = SlidePage(
                deck_id=deck_id,
                page_number=slide["page_number"],
                text_content=slide["text_content"],
                image_path=slide["image_path"]
            )

            db.add(new_slide)

        db.commit()

        print("Slides saved successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()