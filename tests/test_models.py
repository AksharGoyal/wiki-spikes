import json
import os
import subprocess
from collections.abc import Iterator
from datetime import date, timedelta

import duckdb
import polars as pl
import pytest

LAST_DAY = date(2026, 12, 31)
USUAL_VIEWS = {"Steady": 1_000, "One_old_spike": 1_000, "Popular": 1_000_000}
LAST_DAY_VIEWS = {
    "Steady": 1_000,
    "One_old_spike": 15_000,
    "Popular": 1_200_000,
    "Unknown": 20_000,
    "Too_small": 9_999,
    "Main_Page": 3_000_000,
    "Special:Search": 500_000,
    "Film:_Part_Two": 90_000,
}
# Enough spikes to fill the top 10, with lower ratios than Too_small
USUAL_VIEWS |= {f"Filler_{n}": 200 for n in range(10)}
LAST_DAY_VIEWS |= {f"Filler_{n}": 10_000 + n for n in range(10)}


@pytest.fixture(scope="module")
def database(
    tmp_path_factory: pytest.TempPathFactory,
) -> Iterator[duckdb.DuckDBPyConnection]:
    """Run the models on 32 small files, one day plus the 31 before it, and connect to the result."""
    folder = tmp_path_factory.mktemp("models")
    for ago in range(32):
        views = LAST_DAY_VIEWS if ago == 0 else dict(USUAL_VIEWS)
        if ago == 7:
            views["One_old_spike"] = 500_000
        rows = pl.DataFrame({"title": list(views), "views": list(views.values())})
        rows.write_parquet(folder / f"{LAST_DAY - timedelta(days=ago)}.parquet")

    path = folder / "test.duckdb"
    subprocess.run(
        ["dbt", "build", "--project-dir", "dbt", "--profiles-dir", "dbt"]
        + ["--target", "local", "--target-path", str(folder / "target")]
        + ["--log-path", str(folder / "logs")]
        + ["--vars", json.dumps({"views_path": str(folder / "*.parquet")})],
        env=os.environ | {"DUCKDB_PATH": str(path)},
        check=True,
    )
    with duckdb.connect(str(path), read_only=True) as connection:
        yield connection


@pytest.fixture(scope="module")
def spikes(database: duckdb.DuckDBPyConnection) -> dict[str, tuple]:
    """Return each title's row in fct_article_spikes."""
    rows = database.sql(
        "select title, day, views, baseline, ratio from fct_article_spikes"
    ).fetchall()
    return {title: tuple(rest) for title, *rest in rows}


@pytest.fixture(scope="module")
def top_titles(database: duckdb.DuckDBPyConnection) -> list[str]:
    """Return the titles in mart_top_spikes, in rank order."""
    rows = database.sql(
        "select title from mart_top_spikes where rank <= 10 order by rank"
    ).fetchall()
    return [title for (title,) in rows]


def test_only_days_with_full_history_are_compared(
    database: duckdb.DuckDBPyConnection,
) -> None:
    days = database.sql("select distinct day from fct_article_spikes").fetchall()
    assert days == [(LAST_DAY,)]


def test_steady_article_has_a_ratio_of_one(spikes: dict[str, tuple]) -> None:
    assert spikes["Steady"] == (LAST_DAY, 1_000, 1_000, 1)


def test_one_old_spike_does_not_raise_the_baseline(spikes: dict[str, tuple]) -> None:
    assert spikes["One_old_spike"] == (LAST_DAY, 15_000, 1_000, 15)


def test_missing_days_count_as_100_views(spikes: dict[str, tuple]) -> None:
    assert spikes["Unknown"] == (LAST_DAY, 20_000, 100, 200)


def test_top_spikes_are_the_ten_biggest_articles(top_titles: list[str]) -> None:
    fillers = [f"Filler_{n}" for n in range(9, 1, -1)]
    assert top_titles == ["Film:_Part_Two", "Unknown", *fillers]


def test_extra_views_are_the_views_above_the_baseline(
    database: duckdb.DuckDBPyConnection,
) -> None:
    rows = database.sql(
        "select extra_views from fct_article_spikes where title = 'One_old_spike'"
    ).fetchall()
    assert rows == [(14_000,)]


def test_second_ranking_has_the_most_extra_views_first(
    database: duckdb.DuckDBPyConnection,
) -> None:
    rows = database.sql(
        "select title from mart_top_spikes where extra_rank <= 10 order by extra_rank"
    ).fetchall()
    fillers = [f"Filler_{n}" for n in range(9, 3, -1)]
    assert [title for (title,) in rows] == [
        "Popular",
        "Film:_Part_Two",
        "Unknown",
        "One_old_spike",
        *fillers,
    ]


def test_article_in_both_rankings_has_one_row(
    database: duckdb.DuckDBPyConnection,
) -> None:
    rows = database.sql(
        "select rank, extra_rank from mart_top_spikes where title = 'Unknown'"
    ).fetchall()
    assert rows == [(2, 3)]


def test_small_articles_are_not_charted(top_titles: list[str]) -> None:
    assert "Too_small" not in top_titles


def test_pages_that_are_not_articles_are_not_charted(top_titles: list[str]) -> None:
    assert not {"Main_Page", "Special:Search"} & set(top_titles)
