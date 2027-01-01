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

- **Window frame** — which of the related rows to use. `range between interval 28 days preceding and interval 1 day preceding` goes by date, so a missing day doesn't pull in an older one.
  **Seen in:** `fct_article_spikes.sql`.

- **CTE (`with ... as`)** — a named step inside a query, so a long query reads from top to bottom.
  **Seen in:** `complete_days`, `history` and `baselines` in `fct_article_spikes.sql`.

- **Median vs mean** — the median is the middle value and the mean is the average. One huge day pulls the mean up, but barely moves the median.
  **Seen in:** the baseline in `fct_article_spikes.sql`.

- **Data test** — a check that dbt runs on a finished table. It passes when its query finds no bad rows.
  **Seen in:** `schema.yml` and `one_row_per_article_per_day.sql`.
  **Read more:** [dbt: data tests](https://docs.getdbt.com/docs/build/data-tests)
