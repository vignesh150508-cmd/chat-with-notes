# 4. The web app

Open `app.py` next to this page. Streamlit builds web pages using only Python.

## The one big idea: the script re-runs

After **every** click or message, Streamlit runs `app.py` again from top to bottom.
Normal variables are lost each time. Two tools solve this:

| Tool | Use it for | In our app |
|---|---|---|
| `st.session_state` | Remembering things for one user | Chat messages, the quiz |
| `@st.cache_resource` | Not repeating slow work | Loading and indexing the notes |

`@st.cache_resource` is a **decorator**: it wraps a function to add behaviour. Here it
says "if you get the same files again, return the saved result".

## Following one question through the code

1. `st.chat_input` returns the question.
2. `engine.search(question, top_k=6)` finds up to 6 chunks.
3. With AI on, `st.write_stream(stream_answer(...))` shows the answer as it arrives.
   With AI off, the chunks themselves are the answer.
4. Both messages are saved in `st.session_state.messages`.
5. On the next run, the loop at the top of `chat_tab` draws them again.

## Why there are so many files

`app.py` contains no search maths, and `search.py` knows nothing about web pages. This is
**separation of concerns**. It is why `ask.py` could reuse the same search in the
terminal, and why the tests run without opening a browser.

## A limit to know about

Each question is searched on its own. If you ask "Explain that more", the app does not
know what "that" means. Fixing this is one of the projects in the next file.

## Check yourself

What happens if you replace `st.session_state.messages` with a normal list
`messages = []` at the top of the file?

<details><summary>Answer</summary>

It becomes empty on every run, so only the newest question would ever be visible.

</details>
