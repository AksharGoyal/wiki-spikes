# Design: wiki-spikes

## Question

Which English Wikipedia articles got far more views than usual yesterday?

Wikipedia already publishes a most-viewed list. This project adds a comparison with each article's normal level.

## Source

Wikimedia's daily `pageview_complete` user file, which separates out detected bots. It is released under CC0.

- About 440–530 MB compressed per day (files from December 2026)
- Usually available between 03:00 and 04:30 UTC the next day
- Wikimedia requires an identifying User-Agent and allows three connections per IP address

## Schedule

Daily at 07:00 UTC on GitHub Actions. Each run also fills any missing day from the past week. Publishing is a separate workflow: it runs after each daily load, and by itself when a change to the tables or the export is merged, without checking for new data.

## Flow

1. **Fetch:** download one day's file to the temporary runner. Wikimedia keeps the original, so no raw copy is stored.
2. **Clean (Polars):** keep English Wikipedia, add up desktop, mobile web and app views, then keep articles with at least 100 views.
3. **Store:** one Parquet file per day in a private Cloudflare R2 bucket. Files are deleted after 60 days, because the baseline only needs 31. An older day can be loaded again from Wikimedia.
4. **Model (DuckDB and dbt):** compare each article's views with its median over the previous 31 days.
5. **Publish:** a small JSON file on GitHub Pages. The chart page is in the [portfolio repo](https://github.com/AksharGoyal/AksharGoyal.github.io) and reads it from there.

## Tables

| Table | One row per |
|---|---|
| `stg_daily_views` | article per day |
| `fct_article_spikes` | article per day, with baseline, ratio and extra views |
| `mart_top_spikes` | the 10 biggest spikes per day by ratio and by extra views, minimum 10,000 views |

## Validation

- **Bad rows:** set aside with a reason. The run fails if they exceed 1%.
- **Bad files:** the run fails if the file is cut short or has no English Wikipedia rows.
- **dbt tests:** each article appears once per day, key columns are never empty, and the newest day has a complete baseline.

## Re-runs and failures

- **Re-run:** replaces that day's file, so nothing is duplicated.
- **Late file:** skipped, and the next run picks it up. The run fails if the file is still missing 48 hours after its day ended, but only after storing the other days.
- **Dropped connection or busy server:** the download is tried up to 4 times, waiting about 10, 20 and 40 seconds. A missing file or a refused request is not tried again, because waiting a minute would not help.
- **Any failure:** the last good chart stays up with its date showing, and the Actions run is marked failed.
- **First 31 days:** loaded by a manual backfill job, a few days at a time.

## Chart

The newest day's 10 biggest spikes as bars, ranked by ratio or by extra views, with a 32-day line and Wikipedia's summary for the selected article.

A small, documented exclusion list removes adult pages and non-articles such as `Main_Page`.

## Alternatives considered

**Source:** Wikipedia's pageview API is simpler, but its daily list only covers top articles. It would miss the normal history of a page that suddenly spikes.

**Storage:**

- **GitHub Releases:** free and needs no extra keys, but it is meant for software versions, not pipeline data.
- **GitHub Actions artifacts:** deleted after 90 days at most.
- **Postgres:** one day takes an estimated 23 MB with an index, against 2.2 MB as Parquet, and nothing here needs a server that is always on.

## Limits

- An article missing from a day had fewer than 100 views. The baseline counts that day as 100, so the ratio for a little-read article is a low estimate.
- Bot filtering is not perfect.
- Views of misspelled titles and redirects are counted separately from the main article.
- The chart shows what spiked, not why.

## Measured

- **Download:** 531 MB took 106 seconds on a GitHub runner.
- **Rows:** 12.0 million English Wikipedia rows on 24 December 2026, falling to about 228,000 articles after cleaning, or 2.2 MB as Parquet.

## To confirm

- How to keep the schedule on. GitHub disables schedules in public repositories after 60 days without activity, and the daily job commits nothing.
