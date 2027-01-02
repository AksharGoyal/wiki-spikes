# Downloading

Getting one large file from Wikimedia without filling memory or trusting half a file.

- **Dump** — a file holding a large copy of a system's data, published for others to download. Wikimedia publishes one pageview dump per day.
  **Seen in:** `BASE_URL` in `fetch.py`.
  **Read more:** [Wikimedia: pageview complete](https://dumps.wikimedia.org/other/pageview_complete/readme.html)

- **Streaming a response** — reading the reply in small pieces instead of loading it all into memory first. The file is nearly 500 MB, but only about one piece is held at a time.
  **Seen in:** `download_day` and `CHUNK_BYTES` in `fetch.py`.
  **Read more:** [httpx: streaming responses](https://www.python-httpx.org/quickstart/#streaming-responses)

- **User-Agent** — a request header that says which program is calling. Wikimedia asks automated programs to identify themselves and may block those that don't.
  **Seen in:** `USER_AGENT` in `fetch.py`.
  **Read more:** [Wikimedia: User-Agent policy](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy)

- **Timeout** — how long to wait before giving up. httpx applies it to each stage, such as connecting or waiting for the next piece, not to the whole download. A slow file that keeps arriving is fine; a silent connection is not.
  **Seen in:** the request in `download_day`. The workflow's 45-minute limit covers the whole job.
  **Read more:** [httpx: timeouts](https://www.python-httpx.org/advanced/timeouts/)

- **`Content-Length`** — a response header giving the body's size in bytes. Comparing it with the size on disk reveals a file that was cut short.
  **Seen in:** `download_day` in `fetch.py`.

- **Write, then rename** — save under a temporary name such as `.part`, and give the file its real name only when it is complete. If the program stops halfway, no later step mistakes the partial file for a finished one.
  **Seen in:** `download_day` in `fetch.py`.
  **Read more:** [Python: Path.replace](https://docs.python.org/3/library/pathlib.html#pathlib.Path.replace)

- **Workflow input** — a value typed in when starting a GitHub Actions workflow by hand. Pass it to the shell through an environment variable, so its text can't be run as a command.
  **Seen in:** the `days` input in `daily.yml`.
  **Read more:** [GitHub: secure use](https://docs.github.com/en/actions/reference/security/secure-use)

- **Write buffer** — Python collects small writes in memory and sends them to disk in batches. Closing the file sends whatever is left, so its size on disk is only reliable after that.
  **Seen in:** `download_day` checks the size after the `with` block.
  **Read more:** [Python: io](https://docs.python.org/3/library/io.html#io.BufferedWriter)

- **Exception family** — errors that share a parent class, so they can be caught together. `httpx.HTTPError` covers both an error reply such as `404` and a connection that drops halfway.
  **Seen in:** the docstring of `download_day`.
  **Read more:** [httpx: exceptions](https://www.python-httpx.org/exceptions/)

- **Custom exception** — an error type of your own, for a case the caller should treat differently. A missing file is normal for a few hours, but a server error is not, so each needs its own type.
  **Seen in:** `NotPublishedError` in `fetch.py`.
  **Read more:** [Python: user-defined exceptions](https://docs.python.org/3/tutorial/errors.html#user-defined-exceptions)

- **Grace period** — how long something may be late before it counts as a problem. Without one, a normal delay raises an alarm, and people learn to ignore alarms.
  **Seen in:** `MAX_DELAY` in `daily.py`.

- **Retry with backoff** — trying a failed request again, waiting longer each time so a struggling server can recover. Only retry errors that may pass, and only work that is safe to repeat.
  **Seen in:** `download_day` in `fetch.py`.
  **Read more:** [Tenacity](https://tenacity.readthedocs.io/en/latest/)

- **Jitter** — a random part added to each wait, so many programs that failed together don't all come back at the same moment.
  **Seen in:** `wait_exponential_jitter` in `fetch.py`.
  **Read more:** [AWS: backoff and jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)
