# 1. Loading and chunking

Open `loader.py` and `chunker.py` next to this page.

## Loading

A file on disk is just **bytes** (numbers from 0 to 255). `load_file` turns bytes into text.

- A `.txt` file: `data.decode("utf-8-sig")`. UTF-8 is the rule that says which bytes
  mean which letter.
- A PDF stores where to draw each letter, not neat paragraphs, so we need the
  `pypdfium2` library. A scanned PDF contains only photos, so there is no text to find.

Every page becomes a dictionary:

    {"source": "os.pdf", "page": 3, "text": "A deadlock happens when..."}

We keep `source` and `page` all the way to the end. That is how the app can tell you
where an answer came from.

**Python to notice**

- `enumerate(texts, start=1)` gives a counter along with each item.
- `raise ValueError("...")` stops with a clear message. `app.py` catches it with
  `try/except` and shows a warning instead of crashing.

## Chunking

Why not search whole pages? A page may cover five topics, so a match does not tell you
which part matters. Tiny pieces are bad too, because one piece may not hold a full idea.

We use 60 words per chunk, and neighbours share 15 words:

    chunk 1: words 0 ........ 59
    chunk 2:          words 45 ........ 104
                      ^ 15 shared words

Without the overlap, a sentence cut at a boundary would not be complete anywhere.

The key line is:

    for start in range(0, len(words), step):     # step = 60 - 15 = 45

So chunks start at words 0, 45, 90 and so on. `words[start:start + size]` is a **slice**.
Going past the end of a list in a slice is safe in Python.

## Check yourself

1. A page has 100 words. Which words are in each chunk?
2. Why must `overlap` be smaller than `size`? (What would `step` be?)

<details><summary>Answers</summary>

1. Words 0-59 and 45-99. The second chunk reaches the end, so the loop stops.
2. If they were equal, `step` would be 0 and we would never move forward. Python's
   `range` gives an error for a step of 0.

</details>
