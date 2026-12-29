# Chat with your notes

Upload your PDF, .txt or .md notes and ask questions about them. The app finds the
matching parts and shows the file and page. With AI turned on, it also writes an
answer with sources and makes quizzes. It remembers your quiz mistakes and makes
practice quizzes from your weak topics.

**Free, private and offline:** the AI runs on your own computer. There is no account, no
API key and no payment.

## Get your own copy

**[Download the ZIP](https://github.com/vignesh150508-cmd/chat-with-notes/archive/refs/heads/main.zip)**
and unzip it, or use Git:

    git clone https://github.com/vignesh150508-cmd/chat-with-notes.git

To keep your own version on GitHub, click **Fork** at the top of this page.

## Run it

You need [Python](https://www.python.org/downloads/). Open a terminal inside the project
folder (the one that contains `app.py`) and run:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Open http://localhost:8501 if the browser does not open by itself. Turn on
**Use the sample notes** and ask "What causes a deadlock?". Press Ctrl+C in the
terminal to stop the app. Search works right away. For AI answers and quizzes, see
[Turn on AI answers](#turn-on-ai-answers-optional-free).

Tested on Windows 11 with Python 3.14. On Mac or Linux, you may need to type `python3`.

Other things to run:

    python ask.py "What is a stack?"      search from the terminal, no web page
    python experiment.py                  compare chunk sizes
    python -m unittest -v test_notes      run the tests

## Learn from it

This project is made for first-year students. Read the lessons in order, with the code
open beside them:

1. [Loading and chunking](learn/1_loading_and_chunking.md)
2. [The maths behind search](learn/2_search_maths.md)
3. [Using the AI](learn/3_using_the_ai.md)
4. [The web app](learn/4_the_web_app.md)
5. [Exercises and interview questions](learn/5_exercises_and_interview.md)
6. [The weak-topic tracker, with a coding challenge](learn/6_weak_topics.md)

## How it works

    your file -> loader.py -> chunker.py -> search.py -> ai.py -> answer
                 text of      small        best         local AI
                 each page    pieces       pieces       (optional)

This design is called **RAG**, Retrieval-Augmented Generation: *retrieve* the right
text first, then let the AI *generate* an answer from it.

| File | Its one job | Read about it in |
|---|---|---|
| `loader.py` | File to text, page by page | [learn/1_loading_and_chunking.md](learn/1_loading_and_chunking.md) |
| `chunker.py` | Long text to small overlapping pieces | [learn/1_loading_and_chunking.md](learn/1_loading_and_chunking.md) |
| `search.py` | Find the best pieces for a question | [learn/2_search_maths.md](learn/2_search_maths.md) |
| `experiment.py` | Measure which settings work best | [learn/2_search_maths.md](learn/2_search_maths.md) |
| `ai.py` | Get an answer or quiz from the local AI | [learn/3_using_the_ai.md](learn/3_using_the_ai.md) |
| `app.py` | The web page | [learn/4_the_web_app.md](learn/4_the_web_app.md) |
| `tracker.py` | Remember quiz answers, find weak topics | [learn/6_weak_topics.md](learn/6_weak_topics.md) |
| `test_challenge.py` | Checks for your own challenge (two fail until you do it) | [learn/6_weak_topics.md](learn/6_weak_topics.md) |
| `ask.py` | The same search, in the terminal | |
| `test_notes.py` | Automatic checks | |
| [learn/5_exercises_and_interview.md](learn/5_exercises_and_interview.md) | Practice, next features, interview questions | |

## Turn on AI answers (optional, free)

The AI runs on your own computer using [Ollama](https://ollama.com/download). There is no
account, no key and no payment.

1. Install Ollama and open it.
2. Download the model once (about 2.5 GB):

       ollama pull qwen3:4b-instruct

3. Start the app and turn on **AI answers**.

Good to know:

- **Speed:** the very first start took about 3.5 minutes on our laptop. Later loads took
  about 25 seconds, and answers about 1 second once loaded. Do not cancel the first one,
  or it starts again.
- **Quality:** this is a small model. It makes more mistakes than big online ones, so
  always check the sources under the answer.
- **Privacy:** your notes stay on your computer.
- **Another model:** change `MODEL` in `ai.py`, then `ollama pull` that model.

## Common problems

| Problem | Fix |
|---|---|
| `File does not exist: app.py` | You are in the wrong folder. `cd` into this one first. |
| "No text found" for a PDF | It is probably scanned photos. It needs OCR, which this app does not do. |
| "Ollama is not running" | Open the Ollama app from the Start menu. |
| "The model is not downloaded" | Run the `ollama pull` command above. |
| Nothing matches | Use words that appear in your notes. See the limits in [learn/2_search_maths.md](learn/2_search_maths.md). |
