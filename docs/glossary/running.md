# Running the code

How the scripts and checks are started, on your machine and on GitHub.

- **`python -m`** — runs a module by its import name, wherever its file is. `uv run fetch.py` fails from the repo's top folder because the file is inside `src/wiki_spikes/`.
  **Seen in:** the `ingest` job in `daily.yml`.
  **Read more:** [Python: -m](https://docs.python.org/3/using/cmdline.html#cmdoption-m)

- **Quoting a variable (`"$DAYS"`)** — keeps the value as one argument, even if it contains spaces.
  **Seen in:** the `ingest` job in `daily.yml`.

- **actionlint** — a tool that checks GitHub workflow files for mistakes before you push them.
  **Read more:** [actionlint](https://github.com/rhysd/actionlint)

- **`argparse`** — Python's built-in way to read values typed after a command. `type=` names a function that converts the text, so a value that is not a number stops the script with a clear message before any work starts.
  **Seen in:** the `--days` argument in `daily.py`.
  **Read more:** [Python: argparse type](https://docs.python.org/3/library/argparse.html#type)

- **Branch** — a separate line of work. Changes stay there until they are checked, so `main` always holds a version that works.
  **Read more:** [GitHub: About branches](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-branches)

- **Pull request (PR)** — a request to merge a branch into `main`. It shows the exact changes, runs the checks, and is the moment to review your own work.
  **Read more:** [GitHub: About pull requests](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)

- **Continuous integration (CI)** — running the format, lint, type and test checks automatically on every pull request, so nobody has to remember to.
  **Seen in:** `checks.yml`.

- **Catch-up run** — a run that looks for every recent day still missing, instead of only doing yesterday. A skipped or failed run is repaired by the next one.
  **Seen in:** `find_missing_days` in `daily.py`.

- **UTC** — the world's reference time, with no daylight saving. Wikimedia's days start and end in UTC, so "yesterday" is worked out in UTC too.
  **Seen in:** `main` in `daily.py`.
  **Read more:** [Python: datetime.now](https://docs.python.org/3/library/datetime.html#datetime.datetime.now)

- **Cron schedule** — five fields that say when a job runs: minute, hour, day of the month, month and day of the week. `*` means every. GitHub reads the time as UTC and may start a little late when it is busy.
  **Seen in:** `daily.yml`.
  **Read more:** [crontab.guru](https://crontab.guru/), which turns a schedule into words

- **Path filter** — the `paths` list under a workflow's `push`. The workflow starts only if the push changed a file that matches.
  **Seen in:** `publish.yml`, so merging a change to the page publishes it, but a change to the docs does not start a run.
  **Read more:** [GitHub: paths](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onpushpull_requestpull_request_targetpathspaths-ignore)

- **Ingest** — bringing data in from outside: here, downloading, cleaning and storing each new day.
  **Seen in:** the `ingest` job in `daily.yml`.

- **Reusable workflow (`workflow_call`)** — a workflow that another one can run as a job, like calling a function. The steps are written once, and the caller decides which secrets and permissions to hand over.
  **Seen in:** `publish.yml`, which `daily.yml` calls and which also runs by itself when the page changes.
  **Read more:** [GitHub: reuse workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)

- **Repository secret** — a value GitHub stores encrypted and hands to a workflow when it runs. It can't be read back, and it is hidden if it appears in a log.
  **Seen in:** the R2 keys in `daily.yml`.
  **Read more:** [GitHub: using secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)

- **Concurrency group** — runs that share a group name take turns instead of running at the same time.
  **Seen in:** `daily.yml`, so a manual run and a scheduled one don't do the same work twice.
  **Read more:** [GitHub: concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)

- **Backfill** — loading past days that were never collected, usually once, when a pipeline starts.
  **Seen in:** running `daily.yml` by hand with more days than usual.

- **Dependabot** — GitHub's tool that warns about libraries with known security problems, and opens pull requests to update old ones.
  **Seen in:** `.github/dependabot.yml`, which checks once a week.
  **Read more:** [GitHub: Dependabot](https://docs.github.com/en/code-security/getting-started/dependabot-quickstart-guide)

- **CodeQL** — GitHub's tool that reads the code itself and looks for security mistakes.
  **Seen in:** the repository's code scanning setting.
  **Read more:** [GitHub: CodeQL](https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql)

- **Output buffering** — when its output isn't going to a terminal, Python collects printed lines and sends them in batches. In a GitHub log, that can look like nothing is happening. `PYTHONUNBUFFERED=1` turns it off.
  **Seen in:** `daily.yml`.
  **Read more:** [Python: PYTHONUNBUFFERED](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONUNBUFFERED)

- **GitHub Pages** — free hosting for plain files: HTML, CSS, JavaScript and data. Nothing runs on the server, so a workflow prepares everything first.
  **Seen in:** the `deploy` job in `publish.yml`.
  **Read more:** [GitHub: publishing with a workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

- **`needs`** — makes a job wait for another one, and skips it if that one fails. If the data is bad, nothing is published and the last good page stays up.
  **Seen in:** the `deploy` job in `publish.yml`.
  **Read more:** [GitHub: jobs that depend on others](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds)

- **Least privilege** — give each job only the access it uses. `deploy` may change the site but uses no R2 keys, and `build` uses the keys but can't change the site.
  **Seen in:** `permissions` in `publish.yml`.
