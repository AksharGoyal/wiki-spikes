// Draws the page from spikes.json, which the daily job writes.

/**
 * One article in either top 10.
 * @typedef {object} Spike
 * @property {string} title - as Wikipedia stores it, with underscores
 * @property {number} views - on the newest day
 * @property {number} baseline - its median daily views over the previous 31 days
 * @property {number} ratio - views divided by baseline
 * @property {number} extra_views - views minus baseline
 * @property {number} rank - its place by ratio, from 1
 * @property {number} extra_rank - its place by extra views, from 1
 * @property {(number | null)[]} history - views per day, oldest first, null under 100
 */

/**
 * One way to order the spikes.
 * @typedef {object} Ranking
 * @property {"rank" | "extra_rank"} rank - the field with each spike's place
 * @property {"ratio" | "extra_views"} value - the field the bars show
 * @property {(value: number) => string} label - writes a bar's value
 * @property {string} help - what the values mean
 */

/**
 * One day of an article's history, placed on the chart.
 * @typedef {object} Point
 * @property {string} day
 * @property {number | null} views
 * @property {number} x
 * @property {number} y
 */

const SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/";
const TOP_COUNT = 10;
const HEIGHT = 240;
const MARGIN = { top: 24, right: 16, bottom: 24, left: 48 };

/** @type {Record<string, Ranking>} */
const RANKINGS = {
  ratio: {
    rank: "rank",
    value: "ratio",
    label: (value) => `${wholeNumber(value)}×`,
    help: "100× means 100 times the article's normal daily views.",
  },
  extra: {
    rank: "extra_rank",
    value: "extra_views",
    label: (value) => `+${shortNumber(value)}`,
    help: "+100K means 100,000 more views than on a normal day.",
  },
};

/**
 * Return the page's element with this id.
 *
 * @param {string} id
 * @returns {any}
 */
function byId(id) {
  return document.getElementById(id);
}

/**
 * Return title with spaces instead of underscores.
 *
 * @param {string} title
 * @returns {string}
 *
 * @example
 * readable("Lemon_pig"); // "Lemon pig"
 */
function readable(title) {
  return title.replaceAll("_", " ");
}

/**
 * Return value rounded to a whole number, with commas.
 *
 * @param {number} value
 * @returns {string}
 *
 * @example
 * wholeNumber(1412.03); // "1,412"
 */
function wholeNumber(value) {
  return Math.round(value).toLocaleString("en");
}

/**
 * Return value in a short form for the axis.
 *
 * @param {number} value
 * @returns {string}
 *
 * @example
 * shortNumber(200000); // "200K"
 */
function shortNumber(value) {
  return value.toLocaleString("en", { notation: "compact" });
}

/**
 * Return the contents of spikes.json.
 *
 * @returns {Promise<{days: string[], spikes: Spike[]}>}
 * @throws {Error} if the file can't be loaded
 */
async function loadChart() {
  const response = await fetch("spikes.json");
  if (!response.ok) {
    throw new Error(`spikes.json returned ${response.status}`);
  }
  return response.json();
}

/**
 * Return the top 10 spikes in one ranking, biggest first.
 *
 * @param {Spike[]} spikes
 * @param {"rank" | "extra_rank"} rank
 * @returns {Spike[]}
 *
 * @example
 * topSpikes([{ title: "B", rank: 2 }, { title: "C", rank: 11 }, { title: "A", rank: 1 }], "rank");
 * // [{ title: "A", rank: 1 }, { title: "B", rank: 2 }]
 */
function topSpikes(spikes, rank) {
  return spikes
    .filter((spike) => spike[rank] <= TOP_COUNT)
    .sort((a, b) => a[rank] - b[rank]);
}

/**
 * Return a bar's width in percent, where the biggest value fills 100.
 *
 * Preconditions:
 * - 0 < value <= biggest
 *
 * @param {number} value
 * @param {number} biggest
 * @returns {number}
 *
 * @example
 * barWidth(50, 200); // 25
 */
function barWidth(value, biggest) {
  return (value / biggest) * 100;
}

/**
 * Return how far across the plot a day goes: 0 for the first, plotWidth for the last.
 *
 * Preconditions:
 * - dayCount >= 2
 * - 0 <= index < dayCount
 *
 * @param {number} index
 * @param {number} dayCount
 * @param {number} plotWidth
 * @returns {number}
 *
 * @example
 * dayToX(0, 32, 620); // 0
 * dayToX(1, 32, 620); // 20
 * dayToX(31, 32, 620); // 620
 */
function dayToX(index, dayCount, plotWidth) {
  return (index / (dayCount - 1)) * plotWidth;
}

/**
 * Return how far down the plot a value goes. SVG counts down from the top.
 *
 * Preconditions:
 * - 0 <= views <= axisMax, and axisMax > 0
 *
 * @param {number} views
 * @param {number} axisMax
 * @param {number} plotHeight
 * @returns {number}
 *
 * @example
 * viewsToY(0, 1000, 200); // 200
 * viewsToY(500, 1000, 200); // 100
 * viewsToY(1000, 1000, 200); // 0
 */
function viewsToY(views, axisMax, plotHeight) {
  return plotHeight - (views / axisMax) * plotHeight;
}

/**
 * Return the next round number at or above value.
 *
 * Preconditions:
 * - value > 0
 *
 * @param {number} value
 * @returns {number}
 *
 * @example
 * roundUp(90323); // 100000
 * roundUp(141203); // 200000
 */
function roundUp(value) {
  const power = 10 ** Math.floor(Math.log10(value));
  return [1, 2, 4, 6, 8, 10].find((step) => step * power >= value) * power;
}

/**
 * Return a new HTML element with its text and class.
 *
 * @param {string} tag
 * @param {string} [text]
 * @param {string} [className]
 * @returns {HTMLElement}
 */
function element(tag, text = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = text; // never innerHTML: titles come from outside
  node.className = className;
  return node;
}

/**
 * Add an SVG shape to parent, and return it.
 *
 * @param {Element} parent
 * @param {string} tag
 * @param {Record<string, string | number>} attributes
 * @param {string} [text]
 * @returns {SVGElement}
 */
function shape(parent, tag, attributes, text = "") {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) {
    node.setAttribute(name, value);
  }
  node.textContent = text;
  parent.append(node);
  return node;
}

/**
 * Replace the bars with one per spike. Choosing a bar calls onSelect with its spike.
 *
 * Preconditions:
 * - spikes is not empty, and is in the ranking's order
 *
 * @param {Spike[]} spikes
 * @param {Ranking} ranking
 * @param {(spike: Spike) => void} onSelect
 */
function drawBars(spikes, ranking, onSelect) {
  const biggest = spikes[0][ranking.value];
  byId("bars").replaceChildren();
  for (const spike of spikes) {
    const value = spike[ranking.value];
    const button = element("button");
    const track = element("span", "", "track");
    const bar = element("span", "", "bar");
    bar.style.width = `${barWidth(value, biggest)}%`;
    track.append(bar, element("span", ranking.label(value), "value"));
    button.append(element("span", readable(spike.title), "title"), track);
    button.title = `${wholeNumber(spike.views)} views, normally ${wholeNumber(spike.baseline)}`;

    button.addEventListener("click", () => {
      for (const other of byId("bars").querySelectorAll("button")) {
        other.setAttribute("aria-pressed", other === button);
      }
      onSelect(spike);
    });

    const item = element("li");
    item.append(button);
    byId("bars").append(item);
  }
}

/**
 * Return the SVG path through points, starting a new line after each missing day.
 *
 * "M" moves to a position without drawing, and "L" draws a line to it.
 *
 * @param {Point[]} points
 * @returns {string}
 *
 * @example
 * linePath([
 *   { day: "2026-12-30", views: 500, x: 0, y: 9 },
 *   { day: "2026-12-31", views: 900, x: 5, y: 2 },
 * ]); // "M0,9L5,2"
 */
function linePath(points) {
  return points
    .map((point, index) => {
      if (point.views === null) return "";
      const joined = index > 0 && points[index - 1].views !== null;
      return `${joined ? "L" : "M"}${point.x},${point.y}`;
    })
    .join("");
}

/**
 * Draw one article's daily views as a line, with a tooltip for the nearest day.
 *
 * Preconditions:
 * - days and history have the same length
 * - at least one day in history is not null
 *
 * @param {string[]} days
 * @param {(number | null)[]} history
 */
function drawLine(days, history) {
  const chart = byId("line-chart");
  const plotWidth = chart.clientWidth - MARGIN.left - MARGIN.right;
  const plotHeight = HEIGHT - MARGIN.top - MARGIN.bottom;
  const axisMax = roundUp(Math.max(...history));
  const points = history.map((views, index) => ({
    day: days[index],
    views,
    x: dayToX(index, days.length, plotWidth),
    y: viewsToY(views ?? 0, axisMax, plotHeight),
  }));

  chart.replaceChildren();
  const svg = shape(chart, "svg", {
    role: "img",
    "aria-labelledby": "line-title",
  });
  const plot = shape(svg, "g", {
    transform: `translate(${MARGIN.left},${MARGIN.top})`,
  });
  for (const value of [0, axisMax / 2, axisMax]) {
    const y = viewsToY(value, axisMax, plotHeight);
    shape(plot, "line", { class: "grid", x2: plotWidth, y1: y, y2: y });
    shape(
      plot,
      "text",
      { x: -8, y: y + 4, "text-anchor": "end" },
      shortNumber(value),
    );
  }
  shape(plot, "text", { y: plotHeight + 20 }, days[0]);
  shape(
    plot,
    "text",
    { x: plotWidth, y: plotHeight + 20, "text-anchor": "end" },
    days.at(-1),
  );

  const guide = shape(plot, "line", {
    class: "grid",
    y2: plotHeight,
    visibility: "hidden",
  });
  shape(plot, "path", { class: "line", d: linePath(points) });
  // A day with a gap on both sides has no line, so it needs a dot to be seen
  points.forEach((point, index) => {
    const alone =
      (points[index - 1]?.views ?? null) === null &&
      (points[index + 1]?.views ?? null) === null;
    const last = index === points.length - 1;
    if (point.views !== null && (alone || last)) {
      shape(plot, "circle", { class: "dot", cx: point.x, cy: point.y, r: 5 });
    }
  });

  const tooltip = element("div", "", "tooltip");
  tooltip.hidden = true;
  chart.append(tooltip);
  chart.onpointermove = (event) => {
    const across =
      event.clientX - chart.getBoundingClientRect().left - MARGIN.left;
    const nearest = Math.round((across / plotWidth) * (days.length - 1));
    const point = points[Math.min(Math.max(nearest, 0), days.length - 1)];
    guide.setAttribute("x1", point.x);
    guide.setAttribute("x2", point.x);
    guide.setAttribute("visibility", "visible");
    tooltip.replaceChildren(
      element("strong", viewsText(point.views)),
      point.day,
    );
    tooltip.hidden = false;
    const left = MARGIN.left + point.x;
    const fits = left + 8 + tooltip.offsetWidth <= chart.clientWidth;
    tooltip.style.left = `${fits ? left + 8 : left - 8 - tooltip.offsetWidth}px`;
  };
  chart.onpointerleave = () => {
    tooltip.hidden = true;
    guide.setAttribute("visibility", "hidden");
  };
}

/**
 * Return a day's views as text, where null means too few to be stored.
 *
 * @param {number | null} views
 * @returns {string}
 *
 * @example
 * viewsText(141203); // "141,203 views"
 * viewsText(null); // "Under 100 views"
 */
function viewsText(views) {
  return views === null ? "Under 100 views" : `${wholeNumber(views)} views`;
}

/**
 * Return the opening sentences of a Wikipedia article.
 *
 * @param {string} title
 * @returns {Promise<string>}
 * @throws {Error} if Wikipedia doesn't answer with the article
 *
 * @example
 * await loadSummary("Tugan_Sokhiev"); // "Tugan Taymurazovich Sokhiev is a Russian conductor."
 */
async function loadSummary(title) {
  const response = await fetch(SUMMARY_URL + encodeURIComponent(title));
  if (!response.ok) {
    throw new Error(`The summary of ${title} returned ${response.status}`);
  }
  const { extract } = await response.json();
  return extract;
}

/**
 * Show the article's opening sentences, or nothing if they can't be loaded.
 *
 * @param {string} title
 */
async function showSummary(title) {
  const summary = byId("summary");
  summary.textContent = "";
  summary.dataset.title = title;
  try {
    const text = await loadSummary(title);
    // A slow answer for an earlier choice must not replace the newest one
    if (summary.dataset.title === title) summary.textContent = text;
  } catch (error) {
    console.error(error); // the charts still work without it
  }
}

/**
 * Show one article's heading, line and table.
 *
 * @param {string[]} days
 * @param {Spike} spike
 */
function showArticle(days, spike) {
  byId("line-title").textContent = `Daily views: ${readable(spike.title)}`;
  byId("line-summary").textContent =
    `${viewsText(spike.views)} on ${days.at(-1)}, ${wholeNumber(spike.ratio)}× the normal ${wholeNumber(spike.baseline)}.`;
  byId("article-link").href =
    `https://en.wikipedia.org/wiki/${encodeURIComponent(spike.title)}`;
  showSummary(spike.title);
  drawLine(days, spike.history);

  const rows = days.map((day, index) => {
    const views = spike.history[index];
    const row = element("tr");
    row.append(
      element("td", day),
      element("td", views === null ? "Under 100" : wholeNumber(views)),
    );
    return row;
  });
  byId("line-table").replaceChildren(...rows.reverse());
}

/** Load the data, draw the bars, and show the first article. */
async function main() {
  const { days, spikes } = await loadChart();
  byId("newest-day").textContent = days.at(-1);

  let selected;
  const showRanking = (name) => {
    const ranking = RANKINGS[name];
    const top = topSpikes(spikes, ranking.rank);
    byId("ranking-help").textContent = ranking.help;
    drawBars(top, ranking, (spike) => {
      selected = spike;
      showArticle(days, spike);
    });
    // Keep the chosen article if it is in this ranking too
    const index = Math.max(top.indexOf(selected), 0);
    byId("bars").querySelectorAll("button")[index].click();
  };
  byId("rankings").addEventListener("change", (event) => {
    showRanking(event.target.value);
  });
  // A browser may restore an earlier choice when the page is reloaded
  showRanking(byId("rankings").querySelector(":checked").value);
  addEventListener("resize", () => drawLine(days, selected.history));
}

main().catch((error) => {
  console.error(error);
  byId("error").textContent =
    "The chart could not be loaded. Please try again later.";
  byId("error").hidden = false;
});
