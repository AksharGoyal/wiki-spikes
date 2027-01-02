# Glossary

Plain-language explanations of the terms used in this project. No prior knowledge assumed. Each entry says what the thing is, why you would care, and **Seen in:** where to find it in this repo. Some also have a **Read more:** link to a good source.

## Topics

- [Spikes](spikes.md) — what the project looks for, and what it compares against.
- [Downloading](downloading.md) — getting one large file safely: streaming, size checks, temporary names and timing.
- [Cleaning](cleaning.md) — turning the raw file into a small table with Polars.
- [Validation](validation.md) — setting bad rows aside, and stopping when there are too many.
- [Modelling](modelling.md) — turning the daily files into spikes with SQL, DuckDB and dbt.
- [Storage](storage.md) — what is temporary, what is kept, and where.
- [Clean code](clean-code.md) — docstrings, doctests, pure functions and other habits that keep the code easy to change.
- [Chart](chart.md) — how the web page reads the data and draws it.
- [Testing](testing.md) — how the tests are built, and how they protect `main`.
- [Running the code](running.md) — starting scripts, passing values in and checking workflow files.
