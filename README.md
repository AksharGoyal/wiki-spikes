# wiki-spikes

A data pipeline, in progress, that will find the English Wikipedia articles getting far more views than usual each day. It is a learning project, built one step at a time.

## Status

Working: downloading a day of pageviews, rejecting bad rows, and storing the cleaned views in Cloudflare R2 as one Parquet file per day. The SQL models, schedule and chart described in the [design](docs/design.md) are not built yet.

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.13 or newer.

```bash
uv sync
```

Run the tests, including the examples in the docstrings:

```bash
uv run pytest
```

## Data

Pageview counts come from Wikimedia's [pageview complete](https://dumps.wikimedia.org/other/pageview_complete/readme.html) files, released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

New terms are explained in the [glossary](docs/glossary/README.md).
