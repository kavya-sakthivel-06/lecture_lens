
from database import engine, Base

import models
import transcript_models
import slide_models
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
