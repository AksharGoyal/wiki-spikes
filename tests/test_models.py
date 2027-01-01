import json
import os
import subprocess
from datetime import date, timedelta

import duckdb
import polars as pl
import pytest

LAST_DAY = date(2026, 12, 31)


@pytest.fixture(scope="module")
def spikes(tmp_path_factory: pytest.TempPathFactory) -> dict[str, tuple]:
    """Run the models on 29 small files, and return the last day's row per title."""
    folder = tmp_path_factory.mktemp("models")
    for ago in range(29):
        views = {"Steady": 1_000, "One_old_spike": 1_000}
        if ago == 7:
            views["One_old_spike"] = 500_000
        if ago == 0:
            views = {"Steady": 1_000, "One_old_spike": 15_000, "Unknown": 20_000}
        rows = pl.DataFrame({"title": list(views), "views": list(views.values())})
        rows.write_parquet(folder / f"{LAST_DAY - timedelta(days=ago)}.parquet")

    database = folder / "test.duckdb"
    subprocess.run(
        ["dbt", "build", "--project-dir", "dbt", "--profiles-dir", "dbt"]
        + ["--target", "local", "--target-path", str(folder / "target")]
        + ["--log-path", str(folder / "logs")]
        + ["--vars", json.dumps({"views_path": str(folder / "*.parquet")})],
        env=os.environ | {"DUCKDB_PATH": str(database)},
        check=True,
    )
    with duckdb.connect(str(database), read_only=True) as connection:
        rows = connection.sql(
            "select title, day, views, baseline, ratio from fct_article_spikes"
        ).fetchall()
    return {title: tuple(rest) for title, *rest in rows}


def test_only_days_with_full_history_are_compared(spikes: dict[str, tuple]) -> None:
    assert {day for day, *_ in spikes.values()} == {LAST_DAY}


def test_steady_article_has_a_ratio_of_one(spikes: dict[str, tuple]) -> None:
    assert spikes["Steady"] == (LAST_DAY, 1_000, 1_000, 1)


def test_one_old_spike_does_not_raise_the_baseline(spikes: dict[str, tuple]) -> None:
    assert spikes["One_old_spike"] == (LAST_DAY, 15_000, 1_000, 15)


def test_missing_days_count_as_100_views(spikes: dict[str, tuple]) -> None:
    assert spikes["Unknown"] == (LAST_DAY, 20_000, 100, 200)
