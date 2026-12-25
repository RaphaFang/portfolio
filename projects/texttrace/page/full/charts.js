/* The Plotly figures. Each function returns { data, layout, links }. `links` says which point stands for which word
   or answer, so that links.js can mark it when somebody points at the same thing in another view. */
import { NAMES, pct, turns } from "./data.js";

/* ---- Colours. Plotly needs plain values, so they are read from the page after every change of theme. */
const probe = document.body.appendChild(Object.assign(document.createElement("i"), { hidden: true }));
const read = (c) => ((probe.style.color = c), getComputedStyle(probe).color.match(/[\d.]+/g).slice(0, 3).map(Number));
const css = (c) => `rgb(${c.map(Math.round)})`;
const mix = (a, b, t) => a.map((v, i) => v * t + b[i] * (1 - t));
const light = (c) => c.map((v) => ((v /= 255) <= 0.04 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
const contrast = (a, b) => { const [x, y] = [light(a), light(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
/* Okabe-Ito colours: every pair stays apart for the three common kinds of colour blindness */
const MODELS = { claude: "#D55E00", deepseek: "#0072B2", gemini: "#56B4E9", gpt_4o: "#009E73", llama: "#F0E442", qwen: "#E69F00" };
export const RING = Object.keys(MODELS);
let C;
export function paint() {
  C = { ink: read("var(--ink)"), soft: read("var(--soft)"), line: read("var(--line)"), card: read("var(--card)"), grey: read("var(--c0)"), human: read("var(--c1)"), ai: read("var(--c2)") };
  C.of = { human: C.human, ai: C.ai, ...Object.fromEntries(RING.map((m) => [m, read(MODELS[m])])) };
  ["polish", "rewrite", "generate", "scratch"].forEach((t, i) => (C.of[t] = mix(C.ai, C.card, 0.4 + 0.2 * i))); // the more AI, the stronger the red
}
export const colour = (name) => css(C.of[name]);
/* The same colour, moved towards the text colour until it is easy to read as text */
export const readable = (name) => { let c = C.of[name]; for (let t = 1; t > 0 && contrast(c, C.card) < 4.5; t -= 0.05) c = mix(C.of[name], C.ink, t); return css(c); };
const on = (fill) => (contrast(fill, [0, 0, 0]) > contrast(fill, [255, 255, 255]) ? "#000" : "#fff");

const base = (more) => ({
  autosize: true, showlegend: false, dragmode: false, paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
  font: { family: "Inter, system-ui, sans-serif", size: 13, color: css(C.soft) },
  hoverlabel: { bgcolor: css(C.card), bordercolor: css(C.line), font: { family: "Inter, system-ui, sans-serif", size: 13, color: css(C.ink) }, align: "left" },
  ...more,
});
const still = { fixedrange: true, zeroline: false };
const each = (n) => Array.from({ length: n }, (_, i) => i + 1);

/* ---- The answer after every word, stacked to 100%. Used for human or AI, and for the six models. */
export function area(D, kind) {
  const p = D.paths[kind], two = kind == "verdict", names = two ? p.names : RING, x = each(D.n), at = names.map((m) => p.names.indexOf(m));
  const fill = (m) => mix(C.of[m], C.card, two ? 0.24 : 0.84);
  const data = [{ x, y: x.map(() => 100), mode: "lines", line: { width: 0 }, customdata: x.map((i) => D.justRead(i, 5)), hovertemplate: "%{customdata}<extra></extra>" }];
  names.forEach((m, j) => data.push({
    x, y: p.rows.map((r) => 100 * r[at[j]]), stackgroup: "one", mode: "lines", fillcolor: css(fill(m)),
    line: { width: j == names.length - 1 ? 0 : two ? 2 : 1, color: css(two ? C.of[m] : C.card) },
    hovertemplate: `${NAMES[m]} <b>%{y:.0f}%</b><extra></extra>`,
  }));
  const shapes = [], annotations = [], write = (o) => annotations.push({ showarrow: false, ...o });
  if (D.n > D.part) for (let a = 0, k = 1; a < D.n; a += D.part, k++) {
    if (a) shapes.push({ type: "line", x0: a + 0.5, x1: a + 0.5, y0: 0, y1: 100, opacity: 0.45, line: { color: css(C.ink), width: 1.5, dash: "dash" } });
    if (Math.min(D.part, D.n - a) > D.n * 0.09) write({ x: a + 1, y: 1, text: `Part ${k}`, xanchor: "left", yanchor: "bottom", font: { size: 12, color: css(C.card) }, bgcolor: css(C.ink), opacity: 0.8, borderpad: 2 });
  }
  let free = 0;
  for (const { word, name } of turns(p).slice(0, 7)) {
    shapes.push({ type: "line", x0: word, x1: word, y0: 0, y1: 100, line: { color: css(C.card), width: 2, dash: "dot" } });
    if (word < free) continue;
    free = word + (0.06 + 0.026 * NAMES[name].length) * D.n; // about as wide as the name
    write({ x: word, y: 101, text: `<b>${NAMES[name]}</b>`, xanchor: word > D.n * 0.85 ? "right" : "left", yanchor: "bottom", font: { color: readable(name) } });
  }
  let below = 0;
  names.forEach((m, j) => {
    const share = p.last[at[j]];
    if (share >= 0.1) write({ x: D.n, y: 100 * (below + share / 2), text: `<b>${NAMES[m]}</b>`, xanchor: "right", xshift: -5, font: { color: on(fill(m)) } });
    below += share;
  });
  return { data, links: [], layout: base({
    margin: { l: 42, r: 14, t: 4, b: 38 }, hovermode: "x unified", shapes, annotations,
    xaxis: { ...still, range: [1, Math.max(D.n, 2)], showgrid: false, title: { text: "Words read", standoff: 4, font: { size: 13 } }, unifiedhovertitle: { text: "<b>After word %{x}</b>" } },
    yaxis: { ...still, range: [0, 110], tickvals: [0, 25, 50, 75, 100], ticktext: ["0%", "25%", "50%", "75%", "100%"], gridcolor: css(C.line) },
  }) };
}

/* ---- From no AI to all AI. Top: the final answer. Bottom: the place after every word. */
export function ruler(D, width, height) {
  const slim = width < 340, gap = (slim ? 58 : 30) / Math.max(120, height - 30), split = (1 - gap) * 0.66; // room for the names between the two parts
  const p = D.paths.task, k = p.names.length, stops = [...Array(k).keys()], where = p.rows.map((r) => r.reduce((s, v, j) => s + v * j, 0)), x = each(D.n);
  const tall = Math.max(30, (1 - split - gap) * (height - 30)), top = Math.max((Math.max(...p.last) * tall) / (tall - 20), 0.3), names = p.names.map((t) => NAMES[t]);
  const note = (t) => { const { words, never } = D.wordsAhead("task:" + t); return never ? `never first, closest after word ${words[0]}` : `first after ${words.length} of ${D.n} words`; };
  const say = x.map((i) => `<b>After word ${i}</b><br>${D.justRead(i)}<br>First: <b>${names[p.lead[i - 1]]}</b> ${pct(Math.max(...p.rows[i - 1]))}`);
  const data = [
    { type: "bar", x: stops, y: p.last, width: 0.62, marker: { color: p.names.map(colour) }, text: p.last.map(pct), textposition: "outside", cliponaxis: false, textfont: { color: css(C.ink) }, hoverinfo: "skip" },
    // full height and not visible, so that a bar of 0% can be pointed at too
    { type: "bar", x: stops, y: stops.map(() => top), width: 1, opacity: 0, customdata: p.names.map((t) => "task:" + t), hoverinfo: "text", hovertext: p.names.map((t, j) => `<b>${names[j]}</b> ${pct(p.last[j])}<br>${note(t)}`) },
    { x: where, y: x, xaxis: "x2", yaxis: "y2", mode: "lines", line: { color: css(C.grey), width: 1.2 }, hoverinfo: "skip" },
    { x: where, y: x, xaxis: "x2", yaxis: "y2", mode: "markers", customdata: x, text: say, hovertemplate: "%{text}<extra></extra>", marker: { size: 6, color: p.lead.map((j) => colour(p.names[j])), line: { color: css(C.card), width: 0.5 } } },
    { x: [where.at(-1)], y: [D.n], xaxis: "x2", yaxis: "y2", mode: "markers", customdata: [D.n], text: [say.at(-1)], hovertemplate: "%{text}<extra></extra>", marker: { size: 14, symbol: "diamond", color: colour(p.names[p.lead.at(-1)]), line: { color: css(C.ink), width: 2 } } },
  ];
  const axis = { ...still, range: [-0.5, k - 0.5], tickvals: stops, gridcolor: css(C.line) };
  return { data, links: [...p.names.map((t, j) => ({ link: "task:" + t, x: j, y: 0, ax: "xaxis", ay: "yaxis" })), ...x.map((i) => ({ link: i, x: where[i - 1], y: i, ax: "xaxis2", ay: "yaxis2" }))],
    layout: base({
      margin: { l: 44, r: 8, t: 4, b: 26 }, hovermode: "closest", barmode: "overlay", bargap: 0,
      xaxis: { ...axis, ticktext: names, tickfont: { color: css(C.ink), size: 12 }, tickangle: slim ? -35 : 0, anchor: "y" }, yaxis: { ...still, range: [0, top], visible: false, domain: [split + gap, 1] },
      xaxis2: { ...axis, ticktext: ["No AI", "", "", "", "All AI"], anchor: "y2" }, yaxis2: { ...still, range: [D.n + Math.max(1, D.n * 0.05), 1 - Math.max(1, D.n * 0.05)], domain: [0, split], showgrid: false, title: { text: "Words read", standoff: 4, font: { size: 13 } }, nticks: 5, anchor: "x2" },
    }) };
}

/* ---- One model in each corner. Likely models pull the answer to their corner. */
const corner = RING.map((_, i) => [Math.sin((i * Math.PI) / 3), Math.cos((i * Math.PI) / 3)]);
export function hexagon(D, upTo = D.n) {
  const p = D.paths.model, at = RING.map((m) => p.names.indexOf(m)), x = each(D.n), first = p.lead.map((j) => p.names[j]);
  const spot = p.rows.map((r) => [0, 1].map((c) => at.reduce((s, j, i) => s + r[j] * corner[i][c], 0)));
  const say = x.map((i) => `<b>After word ${i}</b><br>${D.justRead(i)}<br>` + [...at].sort((a, b) => p.rows[i - 1][b] - p.rows[i - 1][a]).slice(0, 3).map((j) => `<span style="color:${colour(p.names[j])}">■</span> ${NAMES[p.names[j]]} <b>${pct(p.rows[i - 1][j])}</b>`).join("<br>"));
  const now = p.rows[upTo - 1], xs = spot.slice(0, upTo).map((s) => s[0]), ys = spot.slice(0, upTo).map((s) => s[1]);
  const data = [
    { x: corner.flatMap((c) => [0, c[0], null]), y: corner.flatMap((c) => [0, c[1], null]), mode: "lines", line: { color: css(C.line), width: 1, dash: "dot" }, hoverinfo: "skip" },
    { x: [...corner, corner[0]].map((c) => c[0]), y: [...corner, corner[0]].map((c) => c[1]), mode: "lines", line: { color: css(C.line), width: 1.5 }, hoverinfo: "skip" },
    { x: corner.map((c) => c[0]), y: corner.map((c) => c[1]), mode: "markers+text", cliponaxis: false, marker: { size: 12, color: RING.map(colour) }, customdata: RING.map((m) => "model:" + m), hoverinfo: "text",
      text: RING.map((m, i) => `<b>${NAMES[m]}</b> ${pct(now[at[i]])}`), textposition: corner.map((c) => (c[1] > 0.3 ? "top center" : "bottom center")), textfont: { color: RING.map(readable) },
      hovertext: RING.map((m) => { const { words, never } = D.wordsAhead("model:" + m); return `<b>${NAMES[m]}</b><br>${never ? `never first, closest after word ${words[0]}` : `first after ${words.length} of ${D.n} words`}`; }) },
    { x: xs, y: ys, mode: "lines", line: { color: css(C.grey), width: 1.5 }, hoverinfo: "skip" },
    { x: xs, y: ys, mode: "markers", customdata: x, text: say, hovertemplate: "%{text}<extra></extra>", marker: { size: 7, color: first.map(colour), line: { color: css(mix(C.ink, C.card, 0.5)), width: 0.7 } } },
    { x: xs.slice(-1), y: ys.slice(-1), mode: "markers", customdata: [upTo], text: [say[upTo - 1]], hovertemplate: "%{text}<extra></extra>", marker: { size: 21, symbol: "star", color: colour(first[upTo - 1]), line: { color: css(C.ink), width: 2 } } },
  ];
  return { data, links: [...RING.map((m, i) => ({ link: "model:" + m, x: corner[i][0], y: corner[i][1], ax: "xaxis", ay: "yaxis" })), ...x.map((i) => ({ link: i, x: spot[i - 1][0], y: spot[i - 1][1], ax: "xaxis", ay: "yaxis" }))],
    layout: base({
      margin: { l: 4, r: 4, t: 4, b: 4 }, hovermode: "closest",
      xaxis: { ...still, visible: false, range: [-1.45, 1.45], constrain: "domain" }, yaxis: { ...still, visible: false, range: [-1.32, 1.32], constrain: "domain", scaleanchor: "x" },
      annotations: Math.hypot(spot[0][0] - xs.at(-1), spot[0][1] - ys.at(-1)) > 0.4 ? [{ x: spot[0][0], y: spot[0][1], text: "Start", arrowhead: 0, arrowcolor: css(C.grey), ax: spot[0][0] > 0 ? -34 : 34, ay: spot[0][1] > 0 ? 26 : -26, font: { size: 12 } }] : [],
    }) };
}

/* ---- How often the detector is right. Rows: what the text was. Columns: what the detector said. */
export const ROWS = { human: "Person", ai_modified: "AI edited", ai_generated: "AI written" };
export function matrix(T, question, mine) {
  const kind = question == "written" ? "verdict" : question, big = T.cols.length < 6, total = T.texts.map((r) => r.reduce((a, b) => a + b, 0));
  const share = T.texts.map((r, i) => r.map((v) => v / Math.max(1, total[i]))), names = T.rows.map((r) => ROWS[r] ?? NAMES[r]), cols = T.cols.map((c) => (c == "human" ? "Person" : NAMES[c]));
  const ok = (r, c) => (question == "written" ? (r == "human") == (c == "human") : r == c), axis = { ...still, showgrid: false, automargin: true, ticks: "", tickfont: { color: css(C.ink), size: 12 } };
  const shapes = [];
  if (mine) {
    const c = T.cols.indexOf(mine.said), r = T.rows.indexOf(mine.was);
    shapes.push({ type: "rect", x0: c - 0.5, x1: c + 0.5, y0: -0.5, y1: T.rows.length - 0.5, line: { color: css(C.ink), width: 1.5, dash: "dot" } });
    if (r >= 0) shapes.push({ type: "rect", x0: c - 0.47, x1: c + 0.47, y0: r - 0.46, y1: r + 0.46, line: { color: css(C.ink), width: 3 } });
  }
  return {
    data: [{ type: "heatmap", z: share, zmin: 0, zmax: 1, showscale: false, xgap: 3, ygap: 3, colorscale: [[0, css(mix(C.ink, C.card, 0.05))], [1, css(mix(C.ink, C.card, 0.38))]],
      text: T.texts.map((r, i) => r.map((v, j) => (total[i] ? `<b>${pct(share[i][j])}</b>` + (big ? `<br>${v.toLocaleString("en")}` : "") : "–"))), texttemplate: "%{text}", textfont: { color: css(C.ink), size: 13 },
      hovertext: T.texts.map((r, i) => r.map((v, j) => `Was: <b>${names[i]}</b><br>Answer: <b>${cols[j]}</b><br>${v.toLocaleString("en")} of ${total[i].toLocaleString("en")} texts, ${ok(T.rows[i], T.cols[j]) ? "right" : "wrong"}`)), hoverinfo: "text" }],
    links: T.cols.map((c, j) => ({ link: `${kind}:${c}`, x: j, y: 0, ax: "xaxis", ay: "yaxis" })),
    layout: base({ margin: { l: 8, r: 8, t: 8, b: 8 }, shapes,
      xaxis: { ...axis, tickvals: cols.map((_, j) => j), ticktext: cols, side: "top", tickangle: big ? 0 : -35, range: [-0.52, cols.length - 0.48] },
      yaxis: { ...axis, tickvals: names.map((_, i) => i), ticktext: names, ticksuffix: " ", range: [names.length - 0.48, -0.52] } }),
  };
}

/* ---- Wrong answers for each source and year */
export function wrong(T, source, picked, select, width, height) {
  const gap = 46 / Math.max(120, height - 32), low = (1 - gap) * 0.5; // room for the names of the sources
  const share = (g) => g.wrong / g.texts, say = (g, name) => `<b>${name}</b><br>${g.wrong.toLocaleString("en")} of ${g.texts.toLocaleString("en")} texts wrong (${(share(g) * 100).toFixed(1)}%)`;
  const lines = { ICLR: C.human, NeurIPS: C.ai }, faded = (g) => (source && g.source != source) || (picked.length && !picked.includes(g.source) && !picked.includes(`${g.source} ${g.year}`));
  const S = T.sources, high = Math.max(0.01, ...S.map(share)) * 1.3;
  const data = [{ type: "bar", x: S.map((g) => g.source.replace(" ", "<br>")), y: S.map(share), width: 0.6, customdata: S.map((g) => g.source), marker: { color: S.map((g) => css(lines[g.source] ?? C.grey)), opacity: S.map((g) => (faded(g) ? 0.35 : 1)) },
    text: S.map((g) => (share(g) * 100).toFixed(1) + "%"), textposition: "outside", textfont: { color: css(C.ink) }, cliponaxis: false, hovertext: S.map((g) => say(g, g.source)), hoverinfo: "text" }];
  for (const [name, c] of Object.entries(lines)) {
    const Y = T.years.filter((g) => g.source == name);
    data.push({ x: Y.map((g) => g.year), y: Y.map(share), xaxis: "x2", yaxis: "y2", mode: "lines+markers+text", customdata: Y.map((g) => `${name} ${g.year}`), line: { color: css(c), width: 2 }, marker: { size: 9, color: css(c), opacity: Y.map((g) => (faded(g) ? 0.35 : 1)) },
      hovertext: Y.map((g) => say(g, `${name} ${g.year}`)), hoverinfo: "text" });
  }
  const y = { ...still, tickformat: "~%", rangemode: "tozero", gridcolor: css(C.line), nticks: height < 260 ? 3 : 4 };
  return { data, links: [], layout: base({
    margin: { l: 46, r: 10, t: 6, b: 26 }, hovermode: "closest", dragmode: select ? "select" : false, selectdirection: "h", selections: [],
    newselection: { line: { color: css(C.ink), width: 1.5, dash: "dot" } },
    xaxis: { ...still, showgrid: false, tickangle: 0, tickfont: { size: width < 420 ? 10.5 : 13 }, anchor: "y" }, yaxis: { ...y, range: [0, high], domain: [low + gap, 1] },
    xaxis2: { ...still, showgrid: false, range: [2015.6, 2022.4], dtick: 1, tickformat: "d", anchor: "y2" }, yaxis2: { ...y, domain: [0, low], anchor: "x2" },
  }) };
}
