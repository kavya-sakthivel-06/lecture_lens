from extract_slides import extract_slides
from save_slides import save_slides

pdf_path = input("Enter your PDF path: ")

deck_id = int(input("Enter your slide deck ID: "))

slides = extract_slides(
    pdf_path,
    f"uploads/slides/pages/deck_{deck_id}"
)

save_slides(deck_id, slides)

print("Total slides saved:", len(slides))