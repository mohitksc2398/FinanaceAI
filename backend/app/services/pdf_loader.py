
from pathlib import Path

from pypdf import PdfReader


def load_pdf(file_path: str) -> dict:
    """
    Extract text from a PDF while preserving page information.
    """

    path = Path(file_path)

    # 1. Check whether the file exists.
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    # 2. Open the PDF.
    reader = PdfReader(str(path), strict=True)

    # 3. Extract information page by page.
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        extracted_text = page.extract_text() or ""

        pages.append({
            "page_number": page_number,
            "text": extracted_text.strip(),
        })

    # 4. Check whether any readable text was extracted.
    full_text = "\n".join(
        page["text"] for page in pages
    )

    if not full_text.strip():
        raise ValueError(
            "No extractable text found. "
            "The PDF may be scanned or image-based."
        )

    # 5. Return structured document information.
    return {
        "document_name": path.name,
        "total_pages": len(pages),
        "pages": pages,
    }
