# wiki-spikes

[![Checks](https://github.com/AksharGoyal/wiki-spikes/actions/workflows/checks.yml/badge.svg?branch=main&event=push)](https://github.com/AksharGoyal/wiki-spikes/actions/workflows/checks.yml)
[![Daily](https://github.com/AksharGoyal/wiki-spikes/actions/workflows/daily.yml/badge.svg?branch=main)](https://github.com/AksharGoyal/wiki-spikes/actions/workflows/daily.yml)
[![License: MIT](https://img.shields.io/github/license/AksharGoyal/wiki-spikes)](LICENSE)

A daily data pipeline that finds the English Wikipedia articles getting far more views than usual.

**See the result: https://akshargoyal.github.io/wiki-spikes/**

Wikipedia already publishes its most-viewed articles. This project compares each article with its own normal level instead, so it also finds small articles that suddenly get attention. It is a learning project that runs only on free services.

## How it works

```mermaid
flowchart LR
    A[Wikimedia<br>daily file] -->|download| B[Clean and check<br>Polars]
    B -->|one Parquet file per day| C[(Cloudflare R2)]
    C --> D[Compare and test<br>DuckDB and dbt]
    D -->|JSON| E[Chart page<br>GitHub Pages]
```

1. **Download** the day's pageview file, about 500 MB compressed, and check that its size is right.
2. **Clean** it: keep English Wikipedia, set bad rows aside, add up desktop and mobile views, and keep articles with at least 100 views. About 12 million rows become 250,000.
3. **Store** the day as one Parquet file of about 2 MB.
4. **Compare** each article's views with its normal level, the median of the previous 31 days.
5. **Publish** the 10 biggest spikes, ranked by ratio (views ÷ normal) and by extra views (views − normal).

GitHub Actions runs this every day at 07:00 UTC.

## When something goes wrong

| Problem | What happens |
|---|---|
| A run is missed or fails | The next run loads every missing day from the past week |
| The same day is loaded twice | Its file is replaced, so nothing is duplicated |
| Wikimedia publishes late | The day is skipped until the next run. The run fails if the file is still missing 48 hours after the day ended |
| The connection drops, or the server is busy | The download is tried up to 4 times, with longer waits each time. Then the run fails and stores nothing for that day |
| More than 1% of rows are bad | The run fails and stores nothing for that day |
| A dbt test fails, such as for a duplicate article | Nothing is published, and the last good page stays up with its date showing |
| The data is more than 48 hours old | The page says so |

## Limits

- **It shows what spiked, not why.** Some spikes may come from bots that Wikimedia did not filter out.
- **Ratios for little-read articles are low estimates.** A day under 100 views is not stored, so it counts as 100.
- **Brand-new pages rank high by ratio**, because they have no history. `Deaths_in_2027` was second on 1 January 2027.
- **Redirects and misspelled titles** are counted separately from the main article.
- **Articles under 10,000 views** that day are left out, because small numbers jump easily.
- **The schedule can stop.** GitHub turns off schedules in public repositories after 60 days without activity.

The [design](docs/design.md) explains the choices and the alternatives considered.

## Code

| Path | Contents |
|---|---|
| [`src/wiki_spikes/`](src/wiki_spikes/) | Download, clean, check, store and export, in Python |
| [`dbt/`](dbt/) | The SQL tables and their tests |
| [`public/`](public/) | The chart page, in plain HTML, CSS and JavaScript |
| [`tests/`](tests/) | Python tests, which also run the SQL on small made-up files, and JavaScript tests |
| [`.github/workflows/`](.github/workflows/) | `checks.yml` for pull requests, `daily.yml` for new data, `publish.yml` for the page |
| [`docs/glossary/`](docs/glossary/README.md) | Plain-language explanations of the terms used |

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.13 or newer. The tests need no accounts or keys.

```bash
uv sync
uv run pytest
```

The same checks as on GitHub:

```bash
uv run ruff format --check
uv run ruff check
uv run ty check
```

The chart page has its own checks, which need [Node.js](https://nodejs.org/) 22 or newer:

```bash
npm ci
npm run check
```

Running the pipeline itself needs an R2 bucket named `wiki-spikes` and these environment variables: `R2_BUCKET`, `R2_ENDPOINT`, `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. Each day downloads about 500 MB. dbt compares a day only when the 31 days before it are stored, so the first load needs 32 days.

```bash
uv run python -m wiki_spikes.daily --days 32
uv run dbt build --project-dir dbt --profiles-dir dbt
uv run python -m wiki_spikes.export
```

To see the page, serve it and open http://localhost:8000:

```bash
uv run python -m http.server 8000 --directory public
```

## Data

Pageview counts come from Wikimedia's [pageview complete](https://dumps.wikimedia.org/other/pageview_complete/readme.html) files, released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The page loads article summaries from Wikipedia, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

This project is not affiliated with the Wikimedia Foundation. The code is released under the [MIT license](LICENSE).
