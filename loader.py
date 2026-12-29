"""STEP 1 - LOAD: turn a PDF, .txt or .md file into plain text, page by page."""

import pypdfium2 as pdfium

SUPPORTED = ("pdf", "txt", "md")


def load_file(name, data):
    """Return a list of pages: {"source": file name, "page": number, "text": text}.

    `data` is the raw bytes of the file. Using bytes means the same function works
    for a file on disk and for a file uploaded in the browser.
    """
    extension = name.lower().rsplit(".", 1)[-1]

    if extension == "pdf":
        texts = read_pdf(data)
    elif extension in ("txt", "md"):
        # errors="replace" shows a ? symbol for an odd character instead of crashing.
        texts = [data.decode("utf-8-sig", errors="replace")]
    else:
        raise ValueError(f"{name}: only {', '.join(SUPPORTED)} files are supported.")

    pages = []
    for number, text in enumerate(texts, start=1):  # people count pages from 1
        if text.strip():
            pages.append({"source": name, "page": number, "text": text})

    if not pages:
        raise ValueError(
            f"{name}: no text found. If it is a scanned PDF (photos of pages), "
            "it needs OCR first."
        )
    return pages


def read_pdf(data):
    """Return a list with the text of each PDF page."""
    try:
        pdf = pdfium.PdfDocument(data)
    except pdfium.PdfiumError as error:
        raise ValueError("Could not open this PDF. It may be damaged or "
                         "password-protected.") from error
    try:
        return [page.get_textpage().get_text_range() for page in pdf]
    finally:
        pdf.close()
