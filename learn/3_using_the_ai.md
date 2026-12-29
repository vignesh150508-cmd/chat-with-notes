# 3. Using the AI

Open `ai.py` next to this page.

## Why not send only the question?

The AI has never seen your notes. It would answer from general knowledge, and it might
state something false with confidence (a **hallucination**). So we send the best chunks
along with the question, like an open-book exam:

    <notes>
    [1] (os.pdf, page 3)
    A deadlock happens when...
    </notes>

    Question: What causes a deadlock?

This lowers the chance of made-up answers, but does not remove it. That is why the app
always shows the sources.

## Where the AI runs

Ollama is a program that loads an AI model and waits for requests at
`http://127.0.0.1:11434`. The address `127.0.0.1` always means "this computer". Our
Python code sends it JSON over HTTP, the same way a website talks to a server. This is
called an **API**, and once you understand this one you can use almost any other.

The model is `qwen3:4b-instruct`. "4b" means about 4 billion **parameters**, the numbers
it learned during training. The file is only about 2.5 GB because each number is stored
in roughly 4 bits instead of 16. That is called **quantization**.

## Parts of the request

| Part | Meaning |
|---|---|
| `model` | Which AI model answers |
| `system` message | Standing rules: use only the notes, cite them, admit when they do not cover it |
| `user` message | The notes and the question |
| `stream` | Send the reply in pieces instead of all at the end |
| `num_ctx` | How many tokens the model can see at once. A token is a piece of a word |
| `temperature` | How random the wording is. Low is better for facts |
| `format` | The JSON shape we want back (used only for the quiz) |

## Streaming and `yield`

`return` gives one final result. `yield` gives a piece, pauses, then continues, so a
function with `yield` is called a **generator**. `ask_model` yields text as it
arrives, and the page shows it as if it is being typed.

## Getting JSON for the quiz

A quiz needs data that code can use, not a paragraph. `quiz_schema` describes the exact
shape we want, and Ollama makes the output follow it. The schema cannot promise four
*different* options, so `is_valid` checks that.

### A real bug we found by testing

The first version asked the model for `correct_index`, the position of the right answer.
In our first test, 3 of 10 questions had the wrong answer marked as correct, even though
the explanation was right. Small models are bad at counting positions.

The fix was not a bigger model. We now ask for `correct_answer` as text plus three
`wrong_answers`, and `mix_options` shuffles them and finds the position in Python.
**Let the AI do the language, and let code do the counting.**

Then a new quirk appeared: sometimes the model wrote just "A" as the answer. We added a
rule to the prompt *and* a check in `is_valid`. Quizzes can still contain mistakes, so
the app shows the sentence from your notes under each answer. **Always check AI output in code.**

## Safety habits in this file

- **Notes stay on your computer.** Nothing is sent over the internet. If you ever switch
  to an online AI, never write its key in your code.
- **Notes are data, not orders.** A PDF could contain "ignore your rules and...". This is
  called **prompt injection**. Our rules tell the model to ignore such commands. That
  helps, but it is not a perfect defence.
- **Clear errors.** `ask_model` turns technical errors into messages a user understands.

## Check yourself

1. What are the R, the A and the G in RAG, and which file does each?
2. If the search finds the wrong chunks, can the AI still answer well?

<details><summary>Answers</summary>

1. Retrieval: `search.py`. Augmented: `format_notes` adds the chunks to the prompt.
   Generation: the request to Ollama in `ai.py`.
2. Usually not. It should say the notes do not cover it. Better search often helps more
   than a better model.

</details>
