# Chart

How the web page reads the data and draws it. Its code is in the [portfolio repo](https://github.com/AksharGoyal/AksharGoyal.github.io), in `js/`.

- **`fetch`** — how a web page asks for a file or an API. A missing file is not an error to it, so the code must check `response.ok` itself.
  **Seen in:** `loadChart` in `wiki-spikes.js`.
  **Read more:** [MDN: using fetch](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)

- **Scale** — the sum that turns a value into a position on the screen. SVG measures down from the top, so bigger values need smaller `y` numbers.
  **Seen in:** `dayToX` and `viewsToY` in `wiki-spikes-logic.js`.
  **Read more:** [MDN: SVG positions](https://developer.mozilla.org/en-US/docs/Web/SVG/Tutorials/SVG_from_scratch/Positions)

- **`textContent`** — puts text on a page as plain text. `innerHTML` would run any HTML inside it, so a title from outside could add its own code to the page.
  **Seen in:** `element` in `wiki-spikes.js`.

- **`python -m http.server`** — a small web server for trying a page on your own computer. Browsers block `fetch` on a page opened straight from a file.
  **Read more:** [Python: http.server](https://docs.python.org/3/library/http.server.html)

- **`async` and `await`** — `await` pauses a function until an answer arrives, while the rest of the page keeps working. Only an `async` function can use it.
  **Seen in:** `loadSummary` in `wiki-spikes.js`.
  **Read more:** [MDN: async function](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/async_function)

- **Race condition** — when the result depends on which of two things finishes first. If you choose two articles quickly, the first one's text can arrive last and replace the right one.
  **Seen in:** `showSummary` in `wiki-spikes.js`, which checks that the article is still the chosen one.
  **Read more:** [Wikipedia: race condition](https://en.wikipedia.org/wiki/Race_condition)

- **Graceful degradation** — when an extra part fails, the main part keeps working.
  **Seen in:** the summary stays empty if Wikipedia can't be reached, and the charts are still drawn.
  **Read more:** [MDN: graceful degradation](https://developer.mozilla.org/en-US/docs/Glossary/Graceful_degradation)

- **Lookup object** — a table of options, where each name leads to the settings for it. Adding an option means adding an entry, not another `if` in every function.
  **Seen in:** `RANKINGS` in `wiki-spikes.js`, which holds the field, label and help text of each ranking.
  **Read more:** [MDN: working with objects](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Working_with_objects)

- **Radio buttons** — a group where only one option can be on. The browser already handles the keyboard and screen readers, so there is nothing to build. `fieldset` groups them and `legend` names the group.
  **Seen in:** "Rank by" in `projects/wiki-spikes/index.html`.
  **Read more:** [MDN: radio input](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/input/radio)
