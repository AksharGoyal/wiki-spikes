# Validation

Deciding which rows can be trusted, and when to stop.

- **Malformed row** — a line that doesn't have the expected shape, such as a missing column. Every value after the gap shifts one place left, so the numbers land in the wrong columns.
  **Seen in:** `MISSING_ID` in `test_clean.py`. Wikimedia lists this as a [known issue](https://dumps.wikimedia.org/other/pageview_complete/readme.html).

- **Quarantine** — setting bad rows aside with a reason, instead of dropping them silently or stopping at the first one.
  **Seen in:** `add_reason` in `validate.py`.

- **Failure threshold** — the share of bad rows that stops the run. A few are expected in any large file; many suggest the file or its format has changed.
  **Seen in:** `MAX_REJECTED_SHARE` in `validate.py`.

- **Null in a comparison** — in Polars, comparing a missing value gives null, which is neither true nor false. `.fill_null(False)` turns it into a clear "no".
  **Seen in:** `known_access` in `validate.py`.
  **Read more:** [Polars: missing data](https://docs.pola.rs/user-guide/expressions/missing-data/)

- **Valid but misleading data** — rows with the right shape that still give a wrong picture, such as views of a misspelled title counted apart from the real article. Validation can't catch these, so they belong in the project's known limits.

- **Ragged lines** — lines that don't all have the same number of columns. `truncate_ragged_lines=True` cuts off extra columns, and `ignore_errors=True` turns values of the wrong type into null. Both hide problems, so they are only safe because every row is checked afterwards.
  **Seen in:** `read_views` in `clean.py`, followed by `add_reason` in `validate.py`.
  **Read more:** [Polars: scan_csv](https://docs.pola.rs/api/python/stable/reference/api/polars.scan_csv.html)

- **`when` / `then`** — an if / else-if for a whole column. The first condition that is true decides the value, and a row that matches none gets null.
  **Seen in:** `add_reason` in `validate.py`.
  **Read more:** [Polars: when](https://docs.pola.rs/api/python/stable/reference/expressions/api/polars.when.html)
