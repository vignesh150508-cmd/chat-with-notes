"""Automatic checks. They use a fake AI, so Ollama does not need to be running.

    python -m unittest -v test_notes
"""

import io
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

import ai
from ask import load_folder
from chunker import chunk_pages
from loader import load_file
from search import NotesSearch, tokenize
from tracker import load_results, practice_chunks, save_results, topic_report, weak_topics

SAMPLES = Path(__file__).parent / "sample_notes"


class LoaderTests(unittest.TestCase):
    def test_text_file(self):
        pages = load_file("a.txt", "hello".encode())
        self.assertEqual(pages, [{"source": "a.txt", "page": 1, "text": "hello"}])

    def test_pdf_keeps_page_numbers(self):
        try:
            from matplotlib.backends.backend_pdf import PdfPages
            from matplotlib.figure import Figure
        except ImportError:
            self.skipTest("matplotlib is only needed to create the test PDF")
        file = io.BytesIO()
        with PdfPages(file) as pdf:
            for text in ("stacks are LIFO", "", "queues are FIFO"):
                figure = Figure()
                figure.text(0.1, 0.5, text)
                pdf.savefig(figure)
        pages = load_file("a.pdf", file.getvalue())
        self.assertEqual([p["page"] for p in pages], [1, 3])  # blank page 2 is skipped
        self.assertIn("queues are FIFO", pages[1]["text"])

    def test_bad_files_give_clear_errors(self):
        for name, data in [("a.exe", b"x"), ("empty.txt", b"  "), ("bad.pdf", b"x")]:
            with self.subTest(name), self.assertRaises(ValueError):
                load_file(name, data)


class ChunkerTests(unittest.TestCase):
    def page(self, count):
        text = " ".join(f"w{i}" for i in range(count))
        return [{"source": "a", "page": 7, "text": text}]

    def test_overlap_and_no_lost_words(self):
        chunks = chunk_pages(self.page(25), size=10, overlap=3)
        words = [c["text"].split() for c in chunks]
        self.assertEqual(words[0][-3:], words[1][:3])
        self.assertEqual({w for ws in words for w in ws}, {f"w{i}" for i in range(25)})
        self.assertEqual(chunks[0]["page"], 7)

    def test_short_page_is_one_chunk(self):
        self.assertEqual(len(chunk_pages(self.page(10), size=10, overlap=3)), 1)

    def test_overlap_must_be_smaller_than_size(self):
        with self.assertRaises(ValueError):
            chunk_pages(self.page(10), size=5, overlap=5)


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.engine = NotesSearch(chunk_pages(load_folder(SAMPLES)))

    def test_tokenize(self):
        self.assertEqual(tokenize("What are Deadlocks?"), ["deadlock"])
        self.assertEqual(tokenize("processes"), tokenize("process"))

    def test_finds_the_right_passage(self):
        best = self.engine.search("What causes a deadlock?")[0]
        self.assertEqual(best["source"], "operating_systems.md")
        self.assertIn("mutual exclusion", best["text"])

    def test_scores_are_sorted_and_at_most_one(self):
        scores = [r["score"] for r in self.engine.search("process and thread")]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertLessEqual(scores[0], 1.0001)

    def test_unknown_or_empty_question_finds_nothing(self):
        self.assertEqual(self.engine.search("cricket world cup"), [])
        self.assertEqual(self.engine.search(""), [])


class AITests(unittest.TestCase):
    """A tiny fake Ollama replies with whatever each test puts in self.reply."""

    chunks = [{"source": "a.md", "page": 1, "text": "A stack is LIFO"}]

    def setUp(self):
        test = self
        self.status, self.reply, self.received = 200, [], None

        class FakeOllama(BaseHTTPRequestHandler):
            def do_POST(self):
                size = int(self.headers["Content-Length"])
                test.received = json.loads(self.rfile.read(size))
                self.send_response(test.status)
                self.end_headers()
                for piece in test.reply:
                    line = json.dumps({"message": {"content": piece}}) + "\n"
                    self.wfile.write(line.encode())

            def log_message(self, *args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.stop_server)
        patch = mock.patch.object(ai, "URL", f"http://127.0.0.1:{self.server.server_port}")
        patch.start()
        self.addCleanup(patch.stop)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()

    def test_answer_is_streamed_and_notes_are_sent(self):
        self.reply = ["LIFO ", "[1]"]
        answer = list(ai.stream_answer("What is a stack?", self.chunks))
        self.assertEqual(answer, ["LIFO ", "[1]"])
        self.assertIn("A stack is LIFO", self.received["messages"][1]["content"])

    def test_quiz_drops_bad_questions(self):
        good = {"fact": "A stack is LIFO", "topic": " Stack ",
                "question": "q", "question": "q", "correct_answer": "stack",
                "wrong_answers": ["queue", "tree", "array"]}
        repeated = {**good, "wrong_answers": ["stack", "queue", "tree"]}
        letter = {**good, "correct_answer": "A"}
        chinese = {**good, "wrong_answers": ["\u5b83 queue", "tree", "array"]}
        self.reply = [json.dumps({"questions": [good, repeated, letter, chinese]})]
        quiz = ai.make_quiz(self.chunks)
        self.assertEqual(len(quiz), 1)
        self.assertEqual(sorted(quiz[0]["options"]), ["array", "queue", "stack", "tree"])
        self.assertEqual(quiz[0]["options"][quiz[0]["correct_index"]], "stack")
        self.assertEqual((quiz[0]["topic"], quiz[0]["source"], quiz[0]["page"]),
                         ("stack", "a.md", 1))

    def test_broken_quiz_gives_a_clear_error(self):
        self.reply = ['{"questions": [']
        with self.assertRaises(ai.AIError):
            ai.make_quiz(self.chunks)

    def test_missing_model_says_what_to_run(self):
        self.status = 404
        with self.assertRaisesRegex(ai.AIError, "ollama pull"):
            list(ai.stream_answer("q", self.chunks))

    def test_ollama_not_running(self):
        with mock.patch.object(ai, "URL", "http://127.0.0.1:1"):
            with self.assertRaisesRegex(ai.AIError, "not running"):
                list(ai.stream_answer("q", self.chunks))


class TrackerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()  # never touch your real progress file
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "progress.jsonl"

    def answer(self, topic, *results, source="a.pdf"):
        """Pretend to answer questions: True means correct, False means wrong."""
        quiz = [{"topic": topic, "source": source, "page": 2, "correct_index": 0,
                 "question": f"What is {topic}?"} for _ in results]
        save_results(quiz, [0 if right else 1 for right in results], self.file)

    def report(self):
        return topic_report(load_results({"a.pdf"}, self.file))

    def test_no_file_yet(self):
        self.assertEqual(self.report(), [])

    def test_weakest_topic_comes_first(self):
        self.answer("stack", True, True, True)
        self.answer("deadlock", False, False, True)
        report = self.report()
        self.assertEqual([row["topic"] for row in report], ["deadlock", "stack"])
        self.assertEqual((report[0]["correct"], report[0]["total"]), (1, 3))

    def test_topics_without_mistakes_are_not_weak(self):
        self.answer("stack", True)
        self.assertEqual(weak_topics(self.report()), [])

    def test_same_topic_written_differently_is_counted_once(self):
        self.answer("flip-flop", True)
        self.answer("Flip Flops", False)
        self.assertEqual([(r["topic"], r["total"]) for r in self.report()],
                         [("flip-flop", 2)])

    def test_other_files_are_ignored(self):
        self.answer("stack", False, source="other.pdf")
        self.assertEqual(self.report(), [])

    def test_practice_finds_notes_about_the_mistake(self):
        self.answer("deadlock", False)
        engine = NotesSearch(chunk_pages(load_folder(SAMPLES)))
        chunks = practice_chunks(engine, weak_topics(self.report()))
        self.assertIn("deadlock", chunks[0]["text"])
        self.assertEqual(len(chunks), len({c["text"] for c in chunks}))


if __name__ == "__main__":
    unittest.main()
