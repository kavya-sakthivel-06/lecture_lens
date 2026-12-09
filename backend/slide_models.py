from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.sql import func
from database import Base


class SlideDeck(Base):
    __tablename__ = "slide_decks"

    id = Column(Integer, primary_key=True, index=True)

    lecture_id = Column(
        Integer,
        ForeignKey("lectures.id"),
        nullable=False
    )

    original_filename = Column(String(255), nullable=False)
    pdf_path = Column(String(500), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class SlidePage(Base):
    __tablename__ = "slide_pages"

    id = Column(Integer, primary_key=True, index=True)

    deck_id = Column(
        Integer,
        ForeignKey("slide_decks.id"),
        nullable=False
    )

    page_number = Column(Integer, nullable=False)
    text_content = Column(Text, nullable=True)
    image_path = Column(String(500), nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "deck_id",
            "page_number",
            name="unique_slide_page"
        ),
    )