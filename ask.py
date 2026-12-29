"""Search your notes from the terminal. Free: no AI, no internet.

    python ask.py "What causes a deadlock?"
    python ask.py "What is a stack?" my_notes
"""

import sys
from pathlib import Path

from chunker import chunk_pages
from loader import SUPPORTED, load_file
from search import NotesSearch


def load_folder(folder):
    pages = []
    for path in sorted(Path(folder).iterdir()):
        if path.suffix.lower().lstrip(".") in SUPPORTED:
            pages.extend(load_file(path.name, path.read_bytes()))
    return pages


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    question = sys.argv[1]
    default = Path(__file__).parent / "sample_notes"
    folder = Path(sys.argv[2]) if len(sys.argv) > 2 else default
    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        return

    chunks = chunk_pages(load_folder(folder))
    if not chunks:
        print(f"No PDF, .txt or .md files in {folder}")
        return

    results = NotesSearch(chunks).search(question, top_k=3)
    if not results:
        print("Nothing in your notes matches that question.")
    for number, result in enumerate(results, start=1):
        print(f"\n[{number}] {result['source']}, page {result['page']}, "
              f"score {result['score']:.2f}\n{result['text']}")


if __name__ == "__main__":
    main()
