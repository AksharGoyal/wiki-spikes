# Storage

Where the data lives, and for how long.

- **Runner** — the temporary GitHub machine that runs a job. Everything on it is deleted when the job ends.
  **Seen in:** `runs-on: ubuntu-latest` in `time-download.yml`.

- **Raw vs derived data** — raw data is what Wikimedia publishes; derived data is what this project makes from it. Wikimedia keeps the raw files, so only the smaller cleaned ones need storing here.
  **Seen in:** the flow in the [design](../design.md).

- **Release asset** — a file attached to a GitHub Release. Each must be under 2 GiB, with no limit on a release's total size. It stays until someone deletes it.
  **Seen in:** the planned home of the daily Parquet files in the [design](../design.md).
  **Read more:** [GitHub: About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
