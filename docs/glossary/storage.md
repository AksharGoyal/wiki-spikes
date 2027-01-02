# Storage

Where the data lives, and for how long.

- **Runner** — the temporary GitHub machine that runs a job. Everything on it is deleted when the job ends.
  **Seen in:** `runs-on: ubuntu-latest` in `daily.yml`.

- **Raw vs derived data** — raw data is what Wikimedia publishes; derived data is what this project makes from it. Wikimedia keeps the raw files, so only the smaller cleaned ones need storing here.
  **Seen in:** the flow in the [design](../design.md).

- **Object storage** — a service that keeps whole files under a name, and lets programs save and fetch them over the internet. Amazon S3 is the best known.
  **Seen in:** the R2 bucket in `storage.py`.
  **Read more:** [Cloudflare: R2](https://developers.cloudflare.com/r2/)

- **Bucket** — a named container for files in object storage.
  **Seen in:** `R2_BUCKET` in `storage.py`.

- **Key** — a file's full name in a bucket, such as `daily_views/2026-12-24.parquet`. The `/` is only part of the name; there are no real folders. Saving to the same key again replaces the file.
  **Seen in:** `day_key` in `storage.py`.

- **S3-compatible** — accepts the same requests as Amazon S3, so S3 tools work once they are pointed at a different address.
  **Seen in:** `endpoint_url` in `make_client`, which lets `boto3` talk to R2.
  **Read more:** [Cloudflare: boto3](https://developers.cloudflare.com/r2/examples/aws/boto3/)

- **Environment variable** — a value given to a program from outside its code. Passwords and keys go here so that they never end up in git.
  **Seen in:** `os.environ["R2_BUCKET"]` in `storage.py`.

- **Least privilege** — giving a key only the access it needs, so a leak does less harm.
  **Seen in:** the R2 token, which can only read and write files in one bucket.

- **Pagination** — getting a long list in parts. S3 returns at most 1,000 names at a time, and a paginator asks for the next part until there are none left.
  **Seen in:** `list_days` in `storage.py`.
  **Read more:** [boto3: paginators](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/paginators.html)

- **Retention** — how long data is kept before it is deleted. Keep enough for the job plus some margin, and check that anything deleted could be made again.
  **Seen in:** the 60-day rule on the R2 bucket, for a baseline that needs 31 days.

- **Lifecycle rule** — a bucket setting that deletes files once they reach a certain age, with no code to run.
  **Read more:** [Cloudflare: object lifecycles](https://developers.cloudflare.com/r2/buckets/object-lifecycles/)
