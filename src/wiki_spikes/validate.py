"""Find rows that can't be trusted, and stop if there are too many."""

import polars as pl

ACCESS_METHODS = ["desktop", "mobile-web", "mobile-app"]
MAX_REJECTED_SHARE = 0.01


def add_reason(rows: pl.LazyFrame) -> pl.LazyFrame:
    """Return rows with a reason column saying what is wrong, or null if nothing is.

    >>> access = ["desktop", "70", None, "desktop"]
    >>> rows = pl.LazyFrame({"access": access, "views": [70, 5, None, None]})
    >>> add_reason(rows).collect()["reason"].to_list()
    [None, 'unknown access method', 'unknown access method', 'views not positive']
    """
    known_access = pl.col("access").is_in(ACCESS_METHODS).fill_null(False)
    positive_views = (pl.col("views") > 0).fill_null(False)
    reason = (
        pl.when(~known_access)
        .then(pl.lit("unknown access method"))
        .when(~positive_views)
        .then(pl.lit("views not positive"))
    )

    return rows.with_columns(reason=reason)


def check_rejected(rejected: int, total: int) -> None:
    """Raise ValueError if there are no rows, or too many were rejected.

    >>> check_rejected(rejected=1, total=100)
    >>> check_rejected(rejected=2, total=100)
    Traceback (most recent call last):
    ValueError: 2 of 100 rows rejected, more than 1%
    >>> check_rejected(rejected=0, total=0)
    Traceback (most recent call last):
    ValueError: no rows found
    """
    if total == 0:
        raise ValueError("no rows found")
    if rejected / total > MAX_REJECTED_SHARE:
        raise ValueError(
            f"{rejected} of {total} rows rejected, more than {MAX_REJECTED_SHARE:.0%}"
        )
