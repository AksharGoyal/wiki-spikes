# wiki-spikes

A daily data pipeline that finds the English Wikipedia articles getting far more views than usual, and publishes them on [a chart page](https://akshargoyal.github.io/wiki-spikes/). It is a learning project, built one step at a time.

## Status

Every step in the [design](docs/design.md) is built, from the download to the chart. Still to do: handling days when Wikimedia publishes its file late.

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
