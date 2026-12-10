from extract_slides import extract_slides

pdf_path = input("Enter the PDF file path: ")

slides = extract_slides(
    pdf_path,
    "uploads/slides/test_pages"
)

print("\nPDF extraction successful!")

for slide in slides:
    print("\nSlide:", slide["page_number"])
    print("Text:", slide["text_content"][:300])
    print("Image:", slide["image_path"])

print("\nTotal slides extracted:", len(slides))