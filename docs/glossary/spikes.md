# Spikes

The idea the project is named after.

- **Spike** — a sudden, short jump above the normal level. Here, an article that gets far more views in a day than it usually does. It is not the software term "spike", which means a small throwaway experiment.
  **Seen in:** the project's name and the `fct_article_spikes` table in the [design](../design.md).

- **Baseline** — the normal level that a new value is compared with. Here, an article's median daily views over the previous 31 days.
  **Seen in:** the model step in the [design](../design.md).

- **Weekly pattern** — many articles are read more on some weekdays than others. A baseline of 31 days holds five of three weekdays and four of the rest, a small imbalance that a median mostly absorbs.
  **Seen in:** the 31-day baseline in the [design](../design.md).

- **Small-number noise** — a ratio jumps easily when the numbers are small. Going from 100 views to 3,000 is 30 times normal, but may be one popular post. Asking for a minimum number of views before ranking keeps these off the chart.
  **Seen in:** the 10,000-view minimum for `mart_top_spikes` in the [design](../design.md).

- **Floor value** — the smallest value used in place of a missing or tiny one, so that a division always has something sensible to divide by.
  **Seen in:** missing days counting as 100 views in `fct_article_spikes.sql`.

- **Ratio vs difference** — two ways to compare a number with normal. The ratio (views ÷ baseline) favors small articles, and the difference (views − baseline) favors big ones. On 1 January 2027, `King_(2026_film)` got 157,536 extra views, but that was only 5 times its normal.
  **Seen in:** `ratio` in `fct_article_spikes.sql`. The project ranks by ratio only, so the page has one number to learn.
