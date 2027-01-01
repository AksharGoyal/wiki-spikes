# Spikes

The idea the project is named after.

- **Spike** — a sudden, short jump above the normal level. Here, an article that gets far more views in a day than it usually does. It is not the software term "spike", which means a small throwaway experiment.
  **Seen in:** the project's name and the `fct_article_spikes` table in the [design](../design.md).

- **Baseline** — the normal level that a new value is compared with. Here, an article's median daily views over the previous 28 days.
  **Seen in:** the model step in the [design](../design.md).

- **Weekly pattern** — many articles are read more on some weekdays than others. A baseline of 28 days is exactly four weeks, so it holds four of each weekday and none counts extra.
  **Seen in:** the 28-day baseline in the [design](../design.md).
