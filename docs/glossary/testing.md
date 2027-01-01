# Testing

Small, fast checks that the code does what it says.

- **Arrange, act, assert** — the three parts of a test: set up the input, call the function, check the result.
  **Seen in:** both tests in `test_clean.py`.

- **`tmp_path`** — an empty folder pytest creates for each test. Tests can write files there without touching real data or each other.
  **Seen in:** `test_clean.py`.
  **Read more:** [pytest: temporary directories](https://docs.pytest.org/en/stable/how-to/tmp_path.html)

- **Test data with a purpose** — each made-up line is there to catch one mistake: another language, a similar wiki name, a title with quotes, a missing page ID.
  **Seen in:** the constants at the top of `test_clean.py`.

- **Branch ruleset** — a GitHub rule that protects a branch. Here it stops anything reaching `main` without a pull request and passing checks.
  **Read more:** [GitHub: About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)

- **Captured output** — pytest hides what a test prints, and shows it only if the test fails, under "Captured stdout call". `pytest -s` shows it straight away.
  **Seen in:** `test_clean.py`, while working out why a check failed.
  **Read more:** [pytest: capturing output](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html)

- **Path vs contents** — a `Path` is only a file's address. `.read_bytes()` or `.read_text()` opens the file and returns what is inside.
  **Seen in:** `test_clean.py`, while working out why a check failed.
