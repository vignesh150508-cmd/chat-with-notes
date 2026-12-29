"""STEP 6 - TRACK: remember quiz answers and find your weak topics.

Every answer is saved as one line of JSON in progress.jsonl, for example:
{"time": "2026-12-29T19:00:00", "source": "os.pdf", "page": 3, "topic": "deadlock",
 "question": "What is a deadlock?", "correct": false}
"""

import json
from datetime import datetime
from pathlib import Path

from search import tokenize

PROGRESS_FILE = Path(__file__).parent / "progress.jsonl"


def save_results(quiz, choices, file=None):
    """Add one line per answered question to the end of the file."""
    now = datetime.now().isoformat(timespec="seconds")
    with open(file or PROGRESS_FILE, "a", encoding="utf-8") as output:
        for question, choice in zip(quiz, choices):
            result = {
                "time": now,
                "source": question["source"],
                "page": question["page"],
                "topic": question["topic"],
                "question": question["question"],
                "correct": choice == question["correct_index"],
            }
            output.write(json.dumps(result, ensure_ascii=False) + "\n")


def load_results(sources, file=None):
    """Read saved answers, keeping only those about the given note files."""
    path = Path(file or PROGRESS_FILE)
    if not path.exists():
        return []  # nothing saved yet
    lines = path.read_text(encoding="utf-8").splitlines()
    results = [json.loads(line) for line in lines if line.strip()]
    return [result for result in results if result["source"] in sources]


def group_by_topic(results):
    """{"deadlock": [result, result], "paging": [result]}

    "flip-flop" and "Flip Flops" become the same words after tokenize, so they are
    counted as one topic. The first name we saw is the one we show.
    """
    names, groups = {}, {}
    for result in results:
        key = tuple(sorted(tokenize(result["topic"])))
        name = names.setdefault(key, result["topic"])
        groups.setdefault(name, []).append(result)
    return groups


# ----------------------------- YOUR CHALLENGE -----------------------------
# This version treats a mistake from last month the same as one from today.
# Improve it so that recent answers count more. See learn/6_weak_topics.md.
def weakness(results):
    """Score one topic from 0 (strong) to 1 (weak)."""
    wrong = sum(not result["correct"] for result in results)
    # The +1 and +2 stop a single answer from giving an extreme score of 0 or 1.
    return (wrong + 1) / (len(results) + 2)
# --------------------------------------------------------------------------


def topic_report(results):
    """Return one summary per topic, weakest first."""
    report = []
    for topic, group in group_by_topic(results).items():
        missed = [result for result in group if not result["correct"]]
        report.append({
            "topic": topic,
            "weakness": weakness(group),
            "correct": len(group) - len(missed),
            "total": len(group),
            "missed": missed,
        })
    return sorted(report, key=lambda row: row["weakness"], reverse=True)


def weak_topics(report, limit=3):
    """The weakest topics that have at least one mistake."""
    return [row for row in report if row["missed"]][:limit]


def practice_chunks(engine, weak, limit=8):
    """Find the parts of the notes that match the questions you got wrong."""
    chunks = []
    for row in weak:
        for missed in row["missed"][-3:]:  # the 3 latest mistakes in this topic
            for chunk in engine.search(f"{row['topic']} {missed['question']}", top_k=3):
                place = (chunk["source"], chunk["page"], chunk["text"])
                if place not in [(c["source"], c["page"], c["text"]) for c in chunks]:
                    chunks.append(chunk)
    return chunks[:limit]
