"""STEP 2 - CHUNK: cut long pages into small overlapping pieces."""


def chunk_pages(pages, size=60, overlap=15):
    """Split every page into chunks of `size` words.

    Neighbouring chunks share `overlap` words, so a sentence cut at the end of one
    chunk still appears in the next one.
    """
    if not 0 <= overlap < size:
        raise ValueError("overlap must be at least 0 and smaller than size")

    chunks = []
    step = size - overlap  # how far we move forward each time

    for page in pages:
        words = page["text"].split()
        for start in range(0, len(words), step):
            piece = words[start:start + size]
            chunks.append({
                "source": page["source"],
                "page": page["page"],
                "text": " ".join(piece),
            })
            if start + size >= len(words):  # this chunk reached the end of the page
                break
    return chunks
