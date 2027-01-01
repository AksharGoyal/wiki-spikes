# Running the code

How the scripts and checks are started, on your machine and on GitHub.

- **`python -m`** — runs a module by its import name, wherever its file is. `uv run fetch.py` fails from the repo's top folder because the file is inside `src/wiki_spikes/`.
  **Seen in:** the last step of `time-download.yml`.
  **Read more:** [Python: -m](https://docs.python.org/3/using/cmdline.html#cmdoption-m)

- **Quoting a variable (`"$DAY"`)** — keeps the value as one argument, even if it contains spaces.
  **Seen in:** the last step of `time-download.yml`.

- **actionlint** — a tool that checks GitHub workflow files for mistakes before you push them.
  **Read more:** [actionlint](https://github.com/rhysd/actionlint)

- **`argparse`** — Python's built-in way to read values typed after a command. `type=` names a function that converts the text, so a badly written date stops the script with a clear message before any work starts.
  **Seen in:** the `day` argument in `main` in `fetch.py`.
  **Read more:** [Python: argparse type](https://docs.python.org/3/library/argparse.html#type)

- **`mkdir(exist_ok=True)`** — creates a folder, and does nothing if it is already there, so the script can be run again safely.
  **Seen in:** `main` in `fetch.py`.
  **Read more:** [Python: Path.mkdir](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)
