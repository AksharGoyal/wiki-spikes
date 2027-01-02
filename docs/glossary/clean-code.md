# Clean code

Habits that make the code easier to read, test and change.

- **Docstring** — the text at the top of a file or function that says what it is for. Type hints already show what goes in and out, so it covers what they can't, such as which errors are raised.
  **Seen in:** every function in `fetch.py`.
  **Read more:** [PEP 257](https://peps.python.org/pep-0257/)

- **Doctest** — an example in a docstring that also runs as a test. It suits functions that only turn inputs into outputs. `download_day` has none, because it would fetch nearly 500 MB each time.
  **Seen in:** the `>>>` lines in `build_url`.
  **Read more:** [Python: doctest](https://docs.python.org/3/library/doctest.html)

- **Precondition** — something that must already be true when a function is called. The caller is responsible for it; the function doesn't check.
  **Seen in:** the `Preconditions:` list in `download_day`.

- **Pure function** — its result depends only on its inputs, and it changes nothing else. It needs no network or files to test.
  **Seen in:** `build_url` in `fetch.py` and `find_missing_days` in `daily.py`.

- **Functional core, imperative shell** — keep decisions in pure functions, and keep network, files and clock in a thin layer around them.
  **Seen in:** `main` in `daily.py` reads the clock and the bucket, then hands plain values to `find_missing_days`.

- **Parse at the edge** — turn outside text into a proper type once, as it comes in. The rest of the code then receives a real value, such as a `date`, and never has to check a string.
  **Seen in:** `list_days` in `storage.py`, which turns file names into dates.

- **Context manager (`with`)** — closes a file or connection when the block ends, even if an error stops it halfway.
  **Seen in:** the streaming request and the output file in `download_day`.
  **Read more:** [Python: with statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement)

- **Extract a function** — moving code out of a longer function and giving it a name, so it can be reused and tested on its own.
  **Seen in:** `clean_day` in `clean.py`, which `run_day` and the tests both call.

- **JSDoc** — JavaScript's version of a docstring: a `/** */` comment above a function. JavaScript has no type hints, so `@param` and `@returns` state the types, and editors show them as you type. `@example` shows a call and its result, but nothing runs it the way a doctest runs.
  **Seen in:** every function in [`wiki-spikes.js`](https://github.com/AksharGoyal/AksharGoyal.github.io/blob/main/js/wiki-spikes.js), in the portfolio repo.
  **Read more:** [TypeScript: JSDoc reference](https://www.typescriptlang.org/docs/handbook/jsdoc-supported-types.html)

- **Functional core, imperative shell** — put decisions and sums in pure functions, and keep the network and the page in a thin layer around them. The core can then be tested without a browser.
  **Seen in:** `wiki-spikes-logic.js` (core) and `wiki-spikes.js` (shell), in the portfolio repo.
