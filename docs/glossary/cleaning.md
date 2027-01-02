# Cleaning

Turning a huge raw file into a small table.

- **Lazy frame** — a Polars plan of work that hasn't run yet. Nothing is read until `.collect()`, so Polars can skip columns and rows it won't need.
  **Seen in:** `read_views` and `sum_views` in `clean.py`.
  **Read more:** [Polars: lazy API](https://docs.pola.rs/user-guide/concepts/lazy-api/)

- **Schema** — the name and type of each column, stated up front. Without it, Polars guesses from the first rows, and a `null` page ID further down breaks a column it took for numbers.
  **Seen in:** `SCHEMA` in `clean.py`.

- **Quote character** — CSV readers treat `"` as the start of quoted text. Some article titles contain a real `"`, so that has to be switched off.
  **Seen in:** `quote_char=None` in `read_views`.

- **Parquet** — a compressed file format that stores data by column and remembers each column's type.
  **Seen in:** the file `clean.py` writes.
  **Read more:** [Apache Parquet](https://parquet.apache.org/docs/overview/)

- **Boundary value** — the value right at a limit. Mistakes such as `>` instead of `>=` only show up there, so a test should include it.
  **Seen in:** `Dog`, with exactly 100 views, in the doctest of `sum_views` in `clean.py`.

- **Total first, then filter** — each article has up to three or more rows, one per way of reading. Dropping small rows before adding them up would lose real views, and some articles entirely.
  **Seen in:** the order of steps in `sum_views`.

- **Header row** — a first line holding column names. Wikimedia's files have none, so telling Polars there is one would silently lose the first row of data.
  **Seen in:** `has_header=False` in `read_views`.

- **Delimiter in a prefix** — `WIKI` ends with a space, so it matches the whole first column. Without it, any longer name that starts the same way would match too.
  **Seen in:** `WIKI` in `clean.py`.

- **bz2** — a compression format, like zip for a single file. It makes files very small but is slow to unpack. `bz2.open` unpacks while reading and compresses while writing; a plain `open` does neither.
  **Seen in:** `extract_english` in `clean.py`.
  **Read more:** [Python: bz2](https://docs.python.org/3/library/bz2.html)

- **File modes `"rb"` and `"wb"`** — `r` reads and `w` writes, replacing any existing file. `b` means raw bytes, with no conversion to text.
  **Seen in:** `extract_english` in `clean.py`.
  **Read more:** [Python: open](https://docs.python.org/3/library/functions.html#open)

- **Temporary directory** — a folder that deletes itself when its `with` block ends, even after an error. It suits large working files nobody needs afterwards.
  **Seen in:** `clean_day` in `clean.py`.
  **Read more:** [Python: tempfile](https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory)
