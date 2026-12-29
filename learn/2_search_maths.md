# 2. The maths behind search

Open `search.py` next to this page. The idea: **turn text into vectors, then measure
the angle between them.** This is the vector maths from your maths course, doing real work.

## Step A: clean the words

`tokenize("What are Deadlocks?")` returns `["deadlock"]`. It makes everything lowercase,
removes common words such as "what" and "are", and removes simple plural endings.

## Step B: give each word a weight (TF-IDF)

**TF (term frequency)** is how many times the word appears in this chunk.

**IDF (inverse document frequency)** is how rare the word is across all chunks:

    idf = ln((1 + number of chunks) / (1 + chunks with this word)) + 1

Real numbers from the 11 sample chunks:

| Word | Chunks with it | IDF |
|---|---|---|
| deadlock | 2 | ln(12/3) + 1 = 2.39 |
| process | 4 | ln(12/5) + 1 = 1.88 |
| memory | 6 | ln(12/7) + 1 = 1.54 |

"deadlock" is rarer, so it tells us more about the topic. The weight is TF x IDF.

## Step C: make vectors

The sample notes have 185 different words, so each chunk becomes a list of 185 numbers.
All chunks together form a matrix with 11 rows and 185 columns. We divide each vector
by its length so that every vector has length 1.

## Step D: compare using cosine similarity

    cos(angle) = (A . B) / (|A| |B|)

Both lengths are 1, so this is just the dot product A . B. A score of 1 means the same
direction, and 0 means no words in common.

    scores = self.matrix @ question_vector

`@` is matrix multiplication. That one line compares the question with every chunk.

### Tiny example by hand

Say there are only two words, [stack, queue], and all vectors already have length 1:

    question = [1, 0]     chunk A = [0.8, 0.6]     chunk B = [0, 1]
    A: 1*0.8 + 0*0.6 = 0.8   <- best match
    B: 1*0   + 0*1   = 0

## Why 60 words? We measured it

`experiment.py` asks 10 questions whose correct passage is known:

| Chunk size | Right chunk came 1st | Right chunk in top 4 |
|---|---|---|
| 20 | 4 of 10 | 7 of 10 |
| 40 | 8 of 10 | 10 of 10 |
| **60** | **10 of 10** | **10 of 10** |
| 80 | 7 of 10 | 10 of 10 |
| 120 | 9 of 10 | 10 of 10 |
| 200 | 9 of 10 | 10 of 10 |

Be careful with this result. Ten questions on two short files is a tiny test, and we
picked the best size using the same questions. Your own notes may prefer another size, so
add your own questions to `TESTS`.

## Limits

TF-IDF matches **words, not meaning**. If you ask about "programs that are stuck", it
will not know that you mean deadlock. **Embeddings** fix this: a neural network makes the
vectors, so texts with similar meanings get similar vectors. The rest of the search stays
the same.

## Check yourself

1. If a word appears in every chunk, what is its IDF?
2. Why does "Who won the cricket world cup?" return nothing?

<details><summary>Answers</summary>

1. ln(1) + 1 = 1, the lowest possible weight.
2. None of its words are in the notes, so its vector is all zeros and every score is 0,
   which is below `min_score`.

</details>
