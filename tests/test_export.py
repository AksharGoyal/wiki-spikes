import json
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import duckdb
import pytest

from wiki_spikes.export import build_chart, main, views_by_day


def create_tables(connection: duckdb.DuckDBPyConnection) -> None:
    connection.execute(
        "create table stg_daily_views (day date, title text, views bigint)"
    )
    connection.execute(
        "create table mart_top_spikes (day date, rank bigint, title text, "
        "views bigint, baseline double, ratio double)"
    )


@pytest.fixture
def connection() -> Iterator[duckdb.DuckDBPyConnection]:
    """Give each test its own in-memory database with the two tables, still empty."""
    with duckdb.connect() as connection:
        create_tables(connection)
        yield connection


def test_views_by_day_marks_missing_days(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    connection.execute(
        "insert into stg_daily_views values "
        "('2026-12-30', 'Cat', 150), ('2027-01-01', 'Cat', 900), "
        "('2026-12-31', 'Dog', 200)"
    )
    days = [date(2026, 12, 30), date(2026, 12, 31), date(2027, 1, 1)]

    assert views_by_day(connection, "Cat", days) == [150, None, 900]


def test_build_chart_uses_the_newest_day_in_rank_order(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    connection.execute(
        "insert into stg_daily_views values ('2027-01-01', 'Cat', 20000)"
    )
    connection.execute(
        "insert into mart_top_spikes values "
        "('2026-12-31', 1, 'Old', 50000, 100, 500), "
        "('2027-01-01', 11, 'Only_in_the_other_top_10', 90000, 80000, 1.125), "
        "('2027-01-01', 2, 'Dog', 15000, 100, 150), "
        "('2027-01-01', 1, 'Cat', 20000, 100, 200)"
    )

    chart = build_chart(connection)

    cat = chart["spikes"][0]
    assert [spike["title"] for spike in chart["spikes"]] == ["Cat", "Dog"]
    assert (cat["views"], cat["baseline"], cat["ratio"]) == (20_000, 100, 200)
    assert (chart["days"][0], chart["days"][-1]) == ("2026-12-01", "2027-01-01")
    assert cat["history"] == [None] * 31 + [20_000]
    assert json.loads(json.dumps(chart)) == chart


def test_build_chart_fails_without_spikes(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    with pytest.raises(ValueError, match="no spikes"):
        build_chart(connection)


def test_main_writes_a_file_the_page_can_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    database = tmp_path / "test.duckdb"
    with duckdb.connect(str(database)) as connection:
        create_tables(connection)
        connection.execute(
            "insert into mart_top_spikes values "
            "('2027-01-01', 1, 'Cat', 20000, 100, 200)"
        )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DUCKDB_PATH", str(database))

    main()

    chart = json.loads((tmp_path / "public" / "spikes.json").read_text())
    assert [spike["title"] for spike in chart["spikes"]] == ["Cat"]
