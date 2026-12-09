from pydantic import BaseModel

class LectureCreate(BaseModel):
    title: str
    original_filename: str
    