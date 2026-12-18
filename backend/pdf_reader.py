import pymupdf


TOP_MARGIN = 0.12
BOTTOM_MARGIN = 0.08


def read_page(page: pymupdf.Page) -> str:
    """Return the body text of one page as a single clean line."""
    r = page.rect
    body = pymupdf.Rect(
        r.x0,
        r.y0 + r.height * TOP_MARGIN,
        r.x1,
        r.y1 - r.height * BOTTOM_MARGIN,
    )
    text = page.get_text(clip=body)
    return " ".join(text.split())  # collapse extra spaces and newlines


def read_pdf(pdf_bytes: bytes) -> list[dict]:
    """Read a whole PDF. Returns [{"page": 1, "text": "..."}, ...]."""
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    for i, page in enumerate(doc):
        text = read_page(page)
        if text: 
            pages.append({"page": i + 1, "text": text})
    doc.close()
    return pages