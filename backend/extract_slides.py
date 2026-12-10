import fitz
from pathlib import Path


def extract_slides(pdf_path, output_dir):
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    pdf = fitz.open(pdf_path)

    extracted_slides = []

    for page_index, page in enumerate(pdf):

        page_number = page_index + 1

        # Extract text from the PDF page
        text = page.get_text("text").strip()

        # Convert the page into an image
        pix = page.get_pixmap(
            matrix=fitz.Matrix(1.5, 1.5),
            alpha=False
        )

        image_path = output_dir / f"slide_{page_number}.png"
        pix.save(image_path)

        extracted_slides.append({
            "page_number": page_number,
            "text_content": text,
            "image_path": str(image_path)
        })

    pdf.close()

    return extracted_slides