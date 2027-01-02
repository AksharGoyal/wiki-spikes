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

- **Fixture** — a function that prepares something a test needs. A test asks for it by using its name as a parameter.
  **Seen in:** `bucket` in `conftest.py`, which gives each test an empty bucket.
  **Read more:** [pytest: fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)

- **Fake service** — a stand-in that behaves like the real one, so tests need no account, keys or internet.
  **Seen in:** `mock_aws` in `conftest.py`, which imitates S3 in memory.
  **Read more:** [Moto: getting started](https://docs.getmoto.org/en/latest/docs/getting_started.html)

- **`conftest.py`** — a file whose fixtures every test in the same folder can use without importing them. It helps once two or more test files need the same fixture.
  **Seen in:** `client` and `bucket`, used by `test_storage.py` and `test_daily.py`.
  **Read more:** [pytest: sharing fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#scope-sharing-fixtures-across-classes-modules-packages-or-session)

- **In-memory** — kept only in the running program's memory, not on disk or the internet. It disappears when the program stops.
  **Seen in:** the fake bucket in `test_storage.py`, which is gone as soon as each test ends.

- **Monkeypatch** — pytest's way to replace something for one test and put it back afterwards, such as a function, a setting or the typed command.
  **Seen in:** `test_daily.py`, which swaps the 500 MB download for a tiny file.
  **Read more:** [pytest: monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html)

- **Mock transport** — a stand-in for the network in httpx. It lets a test choose the reply, such as a `404`, without contacting the real server.
  **Seen in:** `reply_with` in `test_fetch.py`.
  **Read more:** [httpx: mock transports](https://www.python-httpx.org/advanced/transports/#mock-transports)

- **`node --test`** — the test runner built into Node.js, so JavaScript tests need no extra library.
  **Seen in:** `wiki-spikes-logic.test.js`, in the portfolio repo.
  **Read more:** [Node.js: test runner](https://nodejs.org/api/test.html)
