# 6. The weak-topic tracker

Open `tracker.py` next to this page. This is the part a general chatbot does not do for
you: it remembers your mistakes across the semester and tests you on them.

## The loop

    take a quiz -> save each answer -> score every topic -> find notes about your mistakes
         ^                                                              |
         +------------------ practice quiz <----------------------------+

## Saving answers

The app forgets everything when it closes, so we write to a file. `progress.jsonl` holds
one JSON object per line:

    {"time": "2026-12-29T19:00:00", "source": "os.pdf", "page": 3, "topic": "deadlock", ...}

- `open(file, "a")` means **append**: add to the end and keep what is already there.
  Using `"w"` would erase your whole history.
- Only your first try at each quiz is saved. Otherwise you could see the answers, press
  the button again and look like an expert.
- The file stays on your computer, and `.gitignore` keeps it off GitHub. To start again,
  delete `progress.jsonl`.

## Scoring a topic

The obvious formula is `wrong / total`. But then one wrong answer out of one gives 1.0,
which looks weaker than 9 wrong out of 10. One answer is not much evidence, so we use:

    weakness = (wrong + 1) / (total + 2)

| Wrong | Total | wrong / total | Our score |
|---|---|---|---|
| 1 | 1 | 1.00 | 0.67 |
| 9 | 10 | 0.90 | 0.83 |
| 0 | 1 | 0.00 | 0.33 |

This is called **Laplace smoothing**. It is used in real machine learning, for example in
spam filters.

## Two bugs we found by testing on a real lecture

1. We told the AI to reuse old topic names. It then filed a question about the "load bit"
   under "active registers". Now it names topics freely, and `group_by_topic` merges names
   such as "flip-flop" and "Flip Flops" in code.
2. A few wrong options began with a Chinese character, which gave away the answer.
   `is_valid` now rejects those questions.

**What is still not perfect:** similar topics such as "address bus" and "address bits"
are counted separately. Challenge 2 fixes this.

---

# Your challenge

## Challenge 1: make the tracker forget

You got "deadlock" wrong a month ago but right today. Someone else got it right a month
ago but wrong today. Who needs practice? Our formula gives both the same score.

**Your job:** change only the function `weakness` in `tracker.py`. Each answer gets a
weight that halves every 7 days:

    weight = 0.5 ** (days_ago / 7)

    weakness = (sum of weights of wrong answers + 1) / (sum of all weights + 2)

An answer from today weighs 1, from 7 days ago 0.5, and from 14 days ago 0.25. This is
**exponential decay**, the same maths as radioactive half-life.

Work out by hand first: one wrong answer from 7 days ago. You should get 0.6.

Then check your code:

    python -m unittest -v test_challenge

All 3 tests should pass. Run `test_notes` too, to make sure nothing else broke.

<details><summary>Hint 1: how do I get days_ago?</summary>

`datetime.fromisoformat(result["time"])` turns the text into a date. Subtracting two dates
gives a `timedelta`, and `.total_seconds() / 86400` turns it into days.

</details>

<details><summary>Hint 2: the shape of the code</summary>

Start `wrong_weight` and `total_weight` at 0. Loop over the results. Work out the weight,
always add it to one total, and add it to the other only when the answer was wrong.

</details>

## Challenge 2: use your real syllabus

`make_quiz(chunks, focus=[...])` already forces the AI to choose topic names from a list.
Add a text box where you type your syllabus units, and pass them as `focus`. Similar
topics will then be counted together.

## Challenge 3: show a chart

Use `st.line_chart` to show your percentage of correct answers per day.

## Interview question

**What makes this different from ChatGPT?**
It keeps a history of my mistakes, scores each topic with smoothing and time decay, and
builds the next quiz from the pages I got wrong. I can explain every formula in it.
(Say "time decay" only after you finish challenge 1!)
