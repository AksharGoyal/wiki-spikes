# Chart

How the web page reads the data and draws it.

- **`fetch`** — how a web page asks for a file or an API. A missing file is not an error to it, so the code must check `response.ok` itself.
  **Seen in:** `loadChart` in `chart.js`.
  **Read more:** [MDN: using fetch](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)

- **Scale** — the sum that turns a value into a position on the screen. SVG measures down from the top, so bigger values need smaller `y` numbers.
  **Seen in:** `dayToX` and `viewsToY` in `chart.js`.
  **Read more:** [MDN: SVG positions](https://developer.mozilla.org/en-US/docs/Web/SVG/Tutorials/SVG_from_scratch/Positions)

- **`textContent`** — puts text on a page as plain text. `innerHTML` would run any HTML inside it, so a title from outside could add its own code to the page.
  **Seen in:** `element` in `chart.js`.

- **`python -m http.server`** — a small web server for trying a page on your own computer. Browsers block `fetch` on a page opened straight from a file.
  **Read more:** [Python: http.server](https://docs.python.org/3/library/http.server.html)
