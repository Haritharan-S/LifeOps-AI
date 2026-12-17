from pathlib import Path

import fitz
import pytesseract

from PIL import Image


def extract_text_from_image(
    file_path: str,
) -> str:
    image = Image.open(file_path)

    text = pytesseract.image_to_string(
        image
    )

    return text.strip()


def extract_text_from_pdf(
    file_path: str,
) -> str:
    document = fitz.open(file_path)

    extracted_pages = []

    for page in document:
        text = page.get_text().strip()

        if text:
            extracted_pages.append(text)
            continue

        # If the PDF contains scanned images,
        # render the page and run OCR.
        pixmap = page.get_pixmap(
            matrix=fitz.Matrix(2, 2)
        )

        image = Image.frombytes(
            "RGB",
            [
                pixmap.width,
                pixmap.height,
            ],
            pixmap.samples,
        )

        ocr_text = pytesseract.image_to_string(
            image
        ).strip()

        if ocr_text:
            extracted_pages.append(
                ocr_text
            )

    document.close()

    return "\n\n".join(
        extracted_pages
    ).strip()


def extract_text(
    file_path: str,
    content_type: str,
) -> str:
    if content_type == "application/pdf":
        return extract_text_from_pdf(
            file_path
        )

    if content_type.startswith("image/"):
        return extract_text_from_image(
            file_path
        )

    raise ValueError(
        f"Unsupported file type: {content_type}"
    )
