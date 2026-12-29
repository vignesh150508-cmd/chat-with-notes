# 5. Exercises, next features and interview questions

## A one-week plan

| Day | Do this |
|---|---|
| 1 | Run the app with the sample notes, then with your own PDF |
| 2 | Read lesson 1. Add `print(chunks[0])` in `ask.py` and look at a chunk |
| 3 | Read lesson 2. Work out one cosine similarity by hand |
| 4 | Close `search.py` and rewrite `to_vector` from memory. Run the tests |
| 5 | Read lesson 3 |
| 6 | Read lesson 4. Do two easy exercises |
| 7 | Add one feature of your own and put the project on GitHub |

## Exercises

**Easy**
1. Show 2 results in `ask.py` instead of 3.
2. Add three words to `STOPWORDS`, then run `experiment.py`. Did the results change?
3. Show the total number of words in the notes under the page title.

**Medium**
4. Add five questions about your own notes to `TESTS` in `experiment.py`.
5. Add a button to download the chat (hint: `st.download_button`).
6. Support `.docx` files in `loader.py` (hint: the `python-docx` library).

**Hard**
7. Make follow-up questions work by including the previous question in the search.
8. Replace TF-IDF with embeddings and compare both using `experiment.py`.
9. Implement BM25, a well-known improvement on TF-IDF.

After each change, run `python -m unittest test_notes`.

## Interview questions

**What does your project do?**
It answers questions from a student's own notes and shows the file and page. It uses RAG:
search first, then an AI answer based on what was found.

**Why not paste the whole PDF into the AI?**
A model can only see a limited amount of text, and long inputs are slower. Searching
sends only the relevant parts and makes it easy to show sources. For one short file, pasting it all is fine.

**Why TF-IDF and not embeddings?**
It is free, runs offline, and I could build it from scratch and explain every line. The
downside is that it matches words, not meaning.

**Why a local model and not an online one?**
It is free, private and works offline. The downside is that a small model makes more
mistakes, which is why the app always shows its sources.

**How do you know that it works?**
I have automatic tests, and I compared chunk sizes on 10 questions with known answers.
It is a small test, so my next step would be more questions from real notes.

**What would break with 10,000 PDFs?**
The matrix stores every word for every chunk, mostly zeros, so memory would run out. I
would use a sparse matrix or a vector database.

Be honest that you built it with AI help. Then show the part you changed yourself and
explain it. That is what an interviewer wants to see.
