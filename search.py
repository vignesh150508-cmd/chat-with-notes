"""STEP 3 - SEARCH: find the chunks that best match a question.

This is TF-IDF with cosine similarity, written from scratch with NumPy.
"""

import re
from collections import Counter

import numpy as np

# Very common words tell us nothing about the topic, so we ignore them.
STOPWORDS = set(
    "a an the is are was were be been do does did can could will would should i you "
    "we they it its this that these those of in on at to for from by with as and or "
    "but if so what which who when where why how me my your explain tell about".split()
)


def tokenize(text):
    """'What are Deadlocks?' -> ['deadlock']"""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [simplify(word) for word in words if word not in STOPWORDS]


def simplify(word):
    """Remove a simple plural ending so 'threads' matches 'thread'."""
    if word.endswith("sses"):                      # processes -> process
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]                           # threads -> thread
    return word


class NotesSearch:
    def __init__(self, chunks):
        if not chunks:
            raise ValueError("There are no chunks to search.")
        self.chunks = chunks
        token_lists = [tokenize(chunk["text"]) for chunk in chunks]

        # Give every different word its own column number.
        vocabulary = sorted({word for tokens in token_lists for word in tokens})
        self.column = {word: i for i, word in enumerate(vocabulary)}

        # IDF: a word found in few chunks gets a high weight.
        chunks_with_word = Counter(w for tokens in token_lists for w in set(tokens))
        counts = np.array([chunks_with_word[w] for w in vocabulary], dtype=np.float32)
        self.idf = np.log((1 + len(chunks)) / (1 + counts)) + 1

        # One row per chunk, one column per word.
        self.matrix = np.array([self.to_vector(tokens) for tokens in token_lists])

    def to_vector(self, tokens):
        """Turn a list of words into a list of numbers with length 1."""
        vector = np.zeros(len(self.column), dtype=np.float32)
        for word, count in Counter(tokens).items():
            if word in self.column:
                vector[self.column[word]] = count  # TF: how often the word appears
        vector *= self.idf
        length = np.linalg.norm(vector)
        return vector / length if length > 0 else vector

    def search(self, question, top_k=4, min_score=0.05):
        """Return up to top_k matching chunks, best first, each with a score."""
        question_vector = self.to_vector(tokenize(question))

        # All vectors have length 1, so the dot product IS the cosine similarity.
        scores = self.matrix @ question_vector

        best = np.argsort(-scores)[:top_k]  # the minus sign sorts high to low
        return [
            {**self.chunks[i], "score": float(scores[i])}
            for i in best if scores[i] >= min_score
        ]
