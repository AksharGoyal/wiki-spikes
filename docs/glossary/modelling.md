# Modelling

Turning the stored daily files into an answer, using SQL.

- **DuckDB** — a database that runs inside another program, with no server to start. It is built for reading many rows at once, and reads Parquet files directly.
  **Seen in:** `read_parquet` in `stg_daily_views.sql`.
  **Read more:** [DuckDB: reading Parquet](https://duckdb.org/docs/stable/data/parquet/overview)

- **dbt** — a tool that runs SQL files in the right order and tests the results. Each file is one `select`, and dbt creates the table.
  **Seen in:** the `dbt/` folder.
  **Read more:** [dbt: what is dbt](https://docs.getdbt.com/docs/introduction)

- **Model** — one SQL file in a dbt project, which becomes one table.
  **Seen in:** `stg_daily_views.sql` and `fct_article_spikes.sql`.

- **`ref`** — how one model names another. dbt uses it to work out which table to build first.
  **Seen in:** `{{ ref('stg_daily_views') }}` in `fct_article_spikes.sql`.

- **Staging, fact and mart** — three kinds of table. Staging (`stg_`) tidies the source, a fact table (`fct_`) holds the measurements, and a mart (`mart_`) is ready for one use, such as a chart.
  **Seen in:** the tables in the [design](../design.md).

- **Window function** — a calculation over rows related to the current one, without merging them into one row as `group by` would.
  **Seen in:** `previous_views` in `fct_article_spikes.sql`, which looks at the same article's earlier days.
  **Read more:** [DuckDB: window functions](https://duckdb.org/docs/stable/sql/functions/window_functions)

- **Window frame** — which of the related rows to use. `range between interval 31 days preceding and interval 1 day preceding` goes by date, so a missing day doesn't pull in an older one.
  **Seen in:** `fct_article_spikes.sql`.

- **CTE (`with ... as`)** — a named step inside a query, so a long query reads from top to bottom.
  **Seen in:** `complete_days`, `history` and `baselines` in `fct_article_spikes.sql`.

- **Median vs mean** — the median is the middle value and the mean is the average. One huge day pulls the mean up, but barely moves the median.
  **Seen in:** the baseline in `fct_article_spikes.sql`.

- **Data test** — a check that dbt runs on a finished table. It passes when its query finds no bad rows.
  **Seen in:** `schema.yml` and `one_row_per_article_per_day.sql`.
  **Read more:** [dbt: data tests](https://docs.getdbt.com/docs/build/data-tests)

- **Seed** — a small CSV file kept in the dbt project, which dbt loads as a table. Good for short lists that people edit by hand.
  **Seen in:** `excluded_titles.csv`, with the reason for each title left out of the chart.
  **Read more:** [dbt: seeds](https://docs.getdbt.com/docs/build/seeds)

- **`row_number()`** — a window function that numbers rows 1, 2, 3 in the order you ask for. With `partition by day`, the numbering starts again each day.
  **Seen in:** `rank` in `mart_top_spikes.sql`.

- **`qualify`** — a filter on the result of a window function. `where` can't do that, because it runs before window functions are worked out.
  **Seen in:** `mart_top_spikes.sql` and `complete_days` in `fct_article_spikes.sql`.
  **Read more:** [DuckDB: qualify](https://duckdb.org/docs/stable/sql/query_syntax/qualify)

- **Namespace** — the part before the colon in titles such as `Special:Search`, which marks pages that aren't articles. Some real titles contain a colon too, so only known namespaces are left out.
  **Seen in:** `mart_top_spikes.sql`.
  **Read more:** [Wikipedia: namespaces](https://en.wikipedia.org/wiki/Wikipedia:Namespace)

- **JSON** — a plain-text format for lists and named values that web pages can read directly. It has no date type, so dates are written as text.
  **Seen in:** `export.py`, which writes the chart's file.
  **Read more:** [Python: json](https://docs.python.org/3/library/json.html)

- **Query parameter (`?`)** — a gap in a query that the database fills with a value. A title containing a quote, such as `New_Year's_Eve`, then can't break the query or be run as SQL.
  **Seen in:** `views_by_day` in `export.py`.
  **Read more:** [DuckDB: prepared statements](https://duckdb.org/docs/stable/sql/query_syntax/prepared_statements)
