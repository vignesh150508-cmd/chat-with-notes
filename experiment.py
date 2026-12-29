"""Which chunk size finds the right passage most often? Measure it, don't guess.

    python experiment.py
"""

from pathlib import Path

from ask import load_folder
from chunker import chunk_pages
from search import NotesSearch

# (question, words that must appear in the correct chunk)
TESTS = [
    ("What causes a deadlock?", "mutual exclusion, hold and wait"),
    ("What is a stack?", "last in, first out"),
    ("What is a queue?", "first in, first out"),
    ("What is a process?", "program in execution"),
    ("What do threads share?", "share code, data and heap"),
    ("What is a page fault?", "page fault occurs"),
    ("Which scheduling uses a quantum?", "called a quantum"),
    ("How do you handle a hash collision?", "chaining and open addressing"),
    ("How fast is search in a balanced binary search tree?", "o(log n)"),
    ("Why is inserting at the front of an array slow?", "every later element must shift"),
]


def count_hits(pages, size, overlap):
    """Return (times the right chunk was 1st, times it was in the top 4)."""
    engine = NotesSearch(chunk_pages(pages, size, overlap))
    first = top4 = 0
    for question, expected in TESTS:
        found = [expected in r["text"].lower() for r in engine.search(question)]
        first += found[:1] == [True]
        top4 += any(found)
    return first, top4


if __name__ == "__main__":
    pages = load_folder(Path(__file__).parent / "sample_notes")
    print(f"size  overlap  right chunk 1st  in top 4   (out of {len(TESTS)})")
    for size, overlap in [(20, 5), (40, 10), (60, 15), (80, 20), (120, 30), (200, 50)]:
        first, top4 = count_hits(pages, size, overlap)
        print(f"{size:4}  {overlap:7}  {first:15}  {top4:8}")
