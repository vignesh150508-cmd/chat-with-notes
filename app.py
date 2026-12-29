"""STEP 5 - APP: the web page that joins all the steps together.

    python -m streamlit run app.py

Streamlit re-runs this whole file from top to bottom after every click.
Anything we want to remember between runs is kept in st.session_state.
"""

import random
from pathlib import Path

import streamlit as st

from ai import AIError, make_quiz, stream_answer
from chunker import chunk_pages
from loader import SUPPORTED, load_file
from search import NotesSearch
from tracker import (load_results, practice_chunks, save_results, topic_report,
                     weak_topics)

SAMPLES = Path(__file__).parent / "sample_notes"


@st.cache_resource(show_spinner="Reading your notes...", max_entries=3)
def build_search(files):
    """Load -> chunk -> index. Cached, so it only runs again when the files change."""
    pages, problems = [], []
    for name, data in files:
        try:
            pages.extend(load_file(name, data))
        except ValueError as error:
            problems.append(str(error))
    chunks = chunk_pages(pages)
    return (NotesSearch(chunks) if chunks else None), problems


def show_sources(sources, is_open):
    with st.expander(f"Sources ({len(sources)})", expanded=is_open):
        for number, chunk in enumerate(sources, start=1):
            st.markdown(f"**[{number}] {chunk['source']}, page {chunk['page']}** "
                        f"(score {chunk['score']:.2f})")
            st.text(chunk["text"])


def chat_tab(engine, use_ai):
    # Messages go in this box, so they always stay above the question field.
    history = st.container()

    # Show the earlier messages again, because the page is redrawn on every run.
    for message in st.session_state.messages:
        with history.chat_message(message["role"]):
            st.markdown(message["text"])
            if message.get("sources"):
                show_sources(message["sources"], message["open"])

    question = st.chat_input("Ask something about your notes")
    if not question:
        return

    with history.chat_message("user"):
        st.markdown(question)

    sources = engine.search(question, top_k=6)
    is_open = not use_ai  # without AI, the passages themselves are the answer
    with history.chat_message("assistant"):
        if not sources:
            answer = "I could not find anything about that in your notes."
            st.markdown(answer)
        elif use_ai:
            try:
                with st.spinner("Thinking... (the first answer can take a few minutes)"):
                    answer = st.write_stream(stream_answer(question, sources))
            except AIError as error:
                answer = f"{error} Here are the matching parts of your notes instead."
                st.warning(answer)
                is_open = True
        else:
            answer = "These parts of your notes match best:"
            st.markdown(answer)
        if sources:
            show_sources(sources, is_open)

    st.session_state.messages += [
        {"role": "user", "text": question},
        {"role": "assistant", "text": answer, "sources": sources,
         "open": is_open},
    ]


def quiz_tab(engine, use_ai):
    if not use_ai:
        st.info("Turn on AI answers in the sidebar to create a quiz.")
        return

    report = topic_report(load_results(note_names()))
    weak = weak_topics(report)

    topic = st.text_input("Quiz topic (leave empty for a mix)")
    left, right = st.columns(2)
    normal = left.button("Make a quiz")
    practice = right.button("Practise my weak topics")
    if practice and not weak:
        st.info("No mistakes saved for these notes yet. Take a normal quiz first.")
        practice = False

    if normal or practice:
        focus = []
        if practice:
            chunks = practice_chunks(engine, weak)
            focus = [row["topic"] for row in weak]
        elif topic:
            chunks = engine.search(topic, top_k=8)
        else:
            chunks = random.sample(engine.chunks, min(8, len(engine.chunks)))
        if not chunks:
            st.warning("Your notes do not mention that topic.")
            return
        try:
            with st.spinner("Writing questions..."):
                st.session_state.quiz = make_quiz(chunks, focus=focus)
                st.session_state.quiz_saved = False
                st.session_state.quiz_number += 1
        except AIError as error:
            st.error(str(error))

    quiz = st.session_state.quiz
    if not quiz:
        return

    # A new form name for each quiz, so old answers are not carried over.
    with st.form(f"quiz-{st.session_state.quiz_number}"):
        choices = [
            st.radio(f"{n}. {q['question']}", range(4), index=None,
                     format_func=lambda i, q=q: q["options"][i],
                     key=f"quiz-{st.session_state.quiz_number}-{n}")
            for n, q in enumerate(quiz, start=1)
        ]
        checked = st.form_submit_button("Check my answers")

    if checked and None in choices:
        st.warning("Answer every question first.")
    elif checked:
        if not st.session_state.quiz_saved:  # only your first try counts
            save_results(quiz, choices)
            st.session_state.quiz_saved = True
        score = sum(c == q["correct_index"] for c, q in zip(choices, quiz))
        st.subheader(f"You scored {score} out of {len(quiz)}")
        for number, (choice, q) in enumerate(zip(choices, quiz), start=1):
            show = st.success if choice == q["correct_index"] else st.error
            show(f"{number}. {q['options'][q['correct_index']]}: {q['explanation']} "
                 f"({q['source']}, page {q['page']})")


def progress_tab():
    report = topic_report(load_results(note_names()))
    if not report:
        st.info("Finish a quiz and your topics will appear here.")
        return

    st.caption("Weakest topics first. Only your first try at each quiz counts.")
    for row in report:
        st.progress(row["correct"] / row["total"],
                    text=f"**{row['topic']}**: {row['correct']} of {row['total']} correct")
        places = sorted({(m["source"], m["page"]) for m in row["missed"]})
        if places:
            st.caption("Revise: " + ", ".join(f"{s}, page {p}" for s, p in places))


def note_names():
    """The names of the note files that are open now."""
    return {name for name, data in st.session_state.files}


st.set_page_config(page_title="Chat with your notes", page_icon="📚")
st.title("📚 Chat with your notes")

st.session_state.setdefault("messages", [])
st.session_state.setdefault("quiz", None)
st.session_state.setdefault("quiz_number", 0)
st.session_state.setdefault("quiz_saved", False)
st.session_state.setdefault("files", None)

with st.sidebar:
    uploads = st.file_uploader("Your notes", type=list(SUPPORTED),
                               accept_multiple_files=True)
    use_samples = st.toggle("Use the sample notes", value=False)
    use_ai = st.toggle("AI answers (free, needs Ollama)", value=False)
    if use_ai:
        st.caption("The AI runs on this computer. Your notes stay here.")
    if st.button("Clear chat"):
        st.session_state.messages = []

files = [(f.name, f.getvalue()) for f in uploads]
if use_samples:
    files += [(p.name, p.read_bytes()) for p in sorted(SAMPLES.glob("*.md"))]
files = tuple(files)

if files != st.session_state.files:  # different notes, so old answers do not apply
    st.session_state.files = files
    st.session_state.messages = []
    st.session_state.quiz = None

if not files:
    st.info("Upload your notes in the sidebar, or turn on the sample notes.")
    st.stop()

engine, problems = build_search(files)
for problem in problems:
    st.warning(problem)
if engine is None:
    st.stop()

st.caption(f"{len(files)} file(s), {len(engine.chunks)} chunks ready to search")
chat, quiz, progress = st.tabs(["Chat", "Quiz", "My progress"])
with quiz:
    quiz_tab(engine, use_ai)
with progress:  # after the quiz, so it includes answers saved a moment ago
    progress_tab()
with chat:
    chat_tab(engine, use_ai)
