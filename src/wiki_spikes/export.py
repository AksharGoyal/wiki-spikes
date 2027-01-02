"""Save the newest day's spikes as one small JSON file for the chart."""

import json
import os
from datetime import date, timedelta
from pathlib import Path

import duckdb

CHART_DAYS = 32  # the newest day plus the 31 it is compared with
OUTPUT_PATH = Path("public/spikes.json")


def last_days(newest: date, count: int) -> list[date]:
    """Return the count days ending on newest, oldest first.

    Preconditions:
    - count >= 1

    >>> [str(day) for day in last_days(date(2027, 1, 1), count=3)]
    ['2026-12-30', '2026-12-31', '2027-01-01']
    """
    return [newest - timedelta(days=ago) for ago in reversed(range(count))]


def views_by_day(
    connection: duckdb.DuckDBPyConnection, title: str, days: list[date]
) -> list[int | None]:
    """Return title's views on each of days, or None where it had under 100."""
    rows = connection.execute(
        "select day, views from stg_daily_views where title = ?", [title]
    ).fetchall()
    views = dict(rows)
    return [views.get(day) for day in days]


def build_chart(connection: duckdb.DuckDBPyConnection) -> dict:
    """Return everything the chart needs for the newest day in mart_top_spikes.

    Raise ValueError if the table is empty.
    """
    newest_day = connection.sql("select max(day) from mart_top_spikes")
    [(newest,)] = newest_day.fetchall()
    if newest is None:
        raise ValueError("no spikes to chart")

    days = last_days(newest, CHART_DAYS)
    rows = connection.execute(
        """
        select title, views, baseline, ratio, extra_views, rank, extra_rank
        from mart_top_spikes
        where day = ?
        order by rank
        """,
        [newest],
    ).fetchall()
    return {
        "days": [str(day) for day in days],
        "spikes": [
            {
                "title": title,
                "views": views,
                "baseline": baseline,
                "ratio": ratio,
                "extra_views": extra_views,
                "rank": rank,
                "extra_rank": extra_rank,
                "history": views_by_day(connection, title, days),
            }
            for title, views, baseline, ratio, extra_views, rank, extra_rank in rows
        ],
    }


def main() -> None:
    """Read the dbt tables and write the chart's file."""
    path = os.environ.get("DUCKDB_PATH", "wiki_spikes.duckdb")
    with duckdb.connect(path, read_only=True) as connection:
        chart = build_chart(connection)

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(chart, indent=4))
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
