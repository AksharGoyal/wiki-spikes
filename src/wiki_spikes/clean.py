"""Turn one raw pageview file into a small table of English Wikipedia views."""

import argparse
import bz2
import tempfile
from datetime import date
from pathlib import Path

import polars as pl

from wiki_spikes.validate import add_reason, check_rejected

WIKI = b"en.wikipedia "
MIN_VIEWS = 100
SCHEMA = {
    "wiki": pl.String,
    "title": pl.String,
    "page_id": pl.String,
    "access": pl.String,
    "views": pl.Int64,
    "hourly": pl.String,
}


def extract_english(raw_path: Path, text_path: Path) -> None:
    """Write the English Wikipedia lines of the compressed raw_path to text_path.

    Preconditions:
    - raw_path is a bz2 file
    """
    with bz2.open(raw_path, "rb") as source, text_path.open("wb") as target:
        for line in source:
            if line.startswith(WIKI):
                target.write(line)


def read_views(text_path: Path) -> pl.LazyFrame:
    """Return the rows of text_path, with the columns in SCHEMA."""
    return pl.scan_csv(
        text_path,
        separator=" ",
        has_header=False,
        schema=SCHEMA,
        quote_char=None,
        ignore_errors=True,
        truncate_ragged_lines=True,
    )


def sum_views(views: pl.LazyFrame, min_views: int) -> pl.LazyFrame:
    """Return each title's total views, keeping totals of at least min_views.

    >>> titles = ["Dog", "Cat", "Cat", "Ant"]
    >>> views = pl.LazyFrame({"title": titles, "views": [100, 70, 50, 99]})
    >>> sum_views(views, min_views=100).collect().rows()
    [('Cat', 120), ('Dog', 100)]
    """
    return (
        views.group_by("title")
        .agg(pl.col("views").sum())
        .filter(pl.col("views") >= min_views)
        .sort("title")
    )


def clean_day(raw_path: Path, parquet_path: Path) -> None:
    """Clean raw_path and save its English Wikipedia views as parquet_path.

    Raise ValueError, and save nothing, if too many rows are bad.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        text_path = Path(temp_dir) / "english.txt"
        extract_english(raw_path, text_path)

        rows = add_reason(read_views(text_path))
        rejected = rows.filter(pl.col("reason").is_not_null()).collect()
        total = rows.select(pl.len()).collect().item()
        check_rejected(rejected.height, total)

        good_rows = rows.filter(pl.col("reason").is_null())
        daily_views = sum_views(good_rows, MIN_VIEWS).collect()

    daily_views.write_parquet(parquet_path)
    print(f"Rejected {rejected.height:,} of {total:,} rows")
    print(f"Kept {daily_views.height:,} articles")


def main() -> None:
    """Clean the day given on the command line and save it as a Parquet file."""
    parser = argparse.ArgumentParser(description="Clean one day of pageviews.")
    parser.add_argument(
        "day", type=date.fromisoformat, help="day to clean, as YYYY-MM-DD"
    )
    args = parser.parse_args()

    data_dir = Path("data")
    raw_path = data_dir / f"pageviews-{args.day:%Y%m%d}-user.bz2"
    parquet_path = data_dir / f"views-{args.day}.parquet"

    clean_day(raw_path, parquet_path)
    print(f"Saved {parquet_path}")


if __name__ == "__main__":
    main()
