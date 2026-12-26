/* Point at something in one view and the same words light up in all the others. Drag or click to keep them.

   A link is the number of a word in the text, or a string:
     "word:ensuring"                                every place where this word is used
     "verdict:ai", "task:generate", "model:claude"  the words after which this answer was first
   The idea and the behaviour come from hover_links.js in TextTrace (MIT, see LICENSE). */
import { NAMES } from "./data.js";

const $ = (id) => document.getElementById(id);
const range = (a, b) => Array.from({ length: Math.abs(b - a) + 1 }, (_, i) => Math.min(a, b) + i);
const plots = new Map(); // element → { kind, links }
let D = null, spans = [];
let kept = null, hovered = null, brush = null; // the selection, the link under the mouse, the current drag

export function use(data, words) {
  if (kept) keep(null);
  [D, spans, hovered, brush] = [data, words, null, null];
}
export function register(plot, kind, links) {
  const isNew = !plots.has(plot);
  plots.set(plot, { kind, links });
  if (isNew) {
    plot.on("plotly_hover", (e) => point(linkOf(plot, e.points[0]), plot));
    plot.on("plotly_unhover", () => point(null));
  }
  refresh();
}
/* Marks are drawn at a place in pixels, so draw them again after a change of size */
export function refresh() { kept ? show(kept) : wipe(); }

/* ---- What belongs to a link: its words, its answers, and whether it is a large part of the text */
const oneWord = (n) => ({ words: [n], answers: D.aheadAt(n) });
const manyWords = (words) => (words.length == 1 ? oneWord(words[0]) : { words, answers: [], wide: true });
function target(link) {
  if (typeof link == "number") return oneWord(link);
  if (link.startsWith("word:")) {
    const words = D.clean.flatMap((w, i) => (w == link.slice(5) ? [i + 1] : []));
    return words.length == 1 ? oneWord(words[0]) : { words, answers: [] };
  }
  const { words } = D.wordsAhead(link);
  return { words, answers: [link], wide: words.length > 1 };
}
function linkOf(plot, p) {
  const { kind, links } = plots.get(plot);
  if (kind == "area") return Math.min(D.n, Math.max(1, Math.round(p.x)));
  return kind == "matrix" ? links[p.x]?.link : p.customdata;
}
const linkOfWord = (w) => (w.dataset.word != null ? "word:" + w.dataset.word : +w.dataset.i + 1);

/* ---- Show it in every view. source is where the mouse is. */
function show(shown, source) {
  const { words, answers, wide } = shown, on = new Set(words), box = $("words"), inText = source && box.contains(source);
  spans.forEach((s, i) => {
    s.classList.toggle("marked", on.has(i + 1) && !wide);
    // one word: fade what comes after it. More words: fade all others.
    s.classList.toggle("faded", (!!wide || !inText) && words.length > 0 && (words.length == 1 ? i >= words[0] : !on.has(i + 1)));
  });
  const first = spans[words[0] - 1];
  if (first && !inText && box.scrollHeight > box.clientHeight) box.scrollTop = first.offsetTop - box.clientHeight / 2;
  const used = new Set(words.map((n) => D.clean[n - 1])), cloud = $("cloud");
  let lit = 0;
  cloud.querySelectorAll(".w").forEach((w) => { const is = used.has(w.dataset.word); w.classList.toggle("on", is); lit += is; });
  cloud.classList.toggle("pointed", lit > 0);
  for (const [plot, info] of plots) {
    const named = words.length == 1 && (kept || plot != source); // a chart under the mouse already shows its own box
    if (plot.offsetParent) draw(plot, info, shown, named ? D.words[words[0] - 1] : "");
  }
}
function wipe() {
  document.querySelectorAll("#words .marked,#words .faded,#cloud .on,#cloud .current").forEach((e) => e.classList.remove("marked", "faded", "on", "current"));
  $("cloud").classList.remove("pointed");
  document.querySelectorAll(".pointers").forEach((e) => e.remove());
}
function inWords({ words, answers }) {
  const names = [...new Set(answers.map((a) => NAMES[a.split(":")[1]]))].join(", ");
  if (words.length != 1) return `${names} ${words.length} words`.trim();
  return `Word ${words[0]}: ${D.words[words[0] - 1]}. First: ${names}`;
}
export function keep(shown, source) {
  kept = shown?.words.length ? shown : null;
  kept ? show(kept, source) : wipe();
  $("picked").hidden = !kept;
  if (kept) $("picked").textContent = `Clear ${kept.words.length} selected word${kept.words.length == 1 ? "" : "s"}`;
  $("spoken").textContent = kept ? "Selected. " + inWords(kept) : "Selection cleared";
  document.dispatchEvent(new CustomEvent("words", { detail: kept }));
}
/* Pointing only shows something while nothing is selected */
function point(link, source) {
  hovered = link;
  if (brush || kept || !D) return;
  link ? show(target(link), source) : wipe();
}
/* For the Play button: the answer after word n, in all views */
export const step = (n) => (kept = null, $("picked").hidden = true, n ? show(oneWord(n)) : wipe());

/* ---- Marks in a layer over the chart. This is faster than drawing the chart again. */
const pixel = (axis, v) => axis._offset + axis.l2p(v);
const placed = (plot, { links }) => links.map((l) => { const x = plot._fullLayout[l.ax], y = plot._fullLayout[l.ay]; return { ...l, axis: { x, y }, px: pixel(x, l.x), py: pixel(y, l.y) }; });
function draw(plot, info, { words, answers, wide }, label) {
  plot.querySelector(".pointers")?.remove();
  const boxes = plot.querySelector(".hoverlayer")?.closest("svg");
  if (!boxes) return;
  const layer = Object.assign(document.createElement("div"), { className: "pointers" });
  boxes.before(layer);
  const add = (kind, left, top, width, height) => Object.assign(layer.appendChild(Object.assign(document.createElement("div"), { className: kind })).style, { left: left + "px", top: top + "px", width: width + "px", height: height + "px" });
  const name = (x, y) => {
    if (!label || layer.querySelector("b")) return;
    const tag = layer.appendChild(Object.assign(document.createElement("b"), { textContent: label })), w = plot.clientWidth;
    Object.assign(tag.style, x > w / 2 ? { right: w - x + 14 + "px" } : { left: x + 14 + "px" }, { top: Math.max(y, 2) + "px" });
  };
  if (info.kind == "area") { // a line for each word, or cover everything outside the selection
    const { xaxis: x, yaxis: y } = plot._fullLayout, top = pixel(y, 100), height = pixel(y, 0) - top;
    if (!wide) words.forEach((n) => add("line", pixel(x, n) - 1, top, 2, height));
    else [0, ...words].forEach((n, k) => { const from = Math.max(n, 1), to = words[k] ?? x.range[1]; if (to - n > 1 || !words[k]) add("veil", pixel(x, from), top, pixel(x, to) - pixel(x, from), height); });
    if (words.length == 1) name(pixel(x, words[0]), top + 8);
    return;
  }
  const on = new Set(words), ahead = new Set(answers), size = words.length == 1 ? 20 : wide ? 5 : 12;
  for (const { link, x, axis, px, py } of placed(plot, info)) {
    if (on.has(link)) { add(wide ? "dot" : "ring", px - size / 2, py - size / 2, size, size); name(px, py - 10); }
    else if (ahead.has(link)) { // an answer: a ring at its corner, or a frame around its column
      if (info.kind == "hexagon") add("ring", px - 14, py - 14, 28, 28);
      else add("column", pixel(axis.x, x - 0.5), axis.y._offset, pixel(axis.x, x + 0.5) - pixel(axis.x, x - 0.5), axis.y._length);
    }
  }
}

/* ---- Mouse: hover, click and drag. Touch: a tap on a chart picks the nearest word. */
const wordUnder = (e) => e.target.closest?.("#words [data-i], #cloud .w");
const boxOf = (e) => e.target.closest?.("#words, #cloud, .plot[data-linked]");
const wordAt = (plot, px) => Math.max(1, Math.min(D.n, Math.round(plot._fullLayout.xaxis.p2l(px - plot.getBoundingClientRect().left - plot._fullLayout.xaxis._offset))));
function brushed({ box, link, x, y }, e) {
  if (box.id == "words") { const w = e.target.closest?.("#words [data-i]"); return w && typeof link == "number" ? range(link, linkOfWord(w)) : null; }
  const info = plots.get(box);
  if (!info || info.kind == "matrix") return null;
  if (info.kind == "area") return range(wordAt(box, x), wordAt(box, e.clientX));
  const r = box.getBoundingClientRect(), inside = (p, a, b) => p >= Math.min(a, b) && p <= Math.max(a, b);
  return placed(box, info).filter((p) => typeof p.link == "number" && inside(p.px + r.left, x, e.clientX) && inside(p.py + r.top, y, e.clientY)).map((p) => p.link).sort((a, b) => a - b);
}
function nearest(plot, e) {
  const info = plots.get(plot);
  if (info.kind == "area") return wordAt(plot, e.clientX);
  const r = plot.getBoundingClientRect(), all = placed(plot, info), far = (p) => Math.hypot(p.px + r.left - e.clientX, p.py + r.top - e.clientY);
  const column = all.find((p) => typeof p.link == "string" && info.kind != "hexagon" && Math.abs(plot._fullLayout[p.ax].p2l(e.clientX - r.left - p.axis.x._offset) - p.x) < 0.5
    && e.clientY - r.top > p.axis.y._offset && e.clientY - r.top < p.axis.y._offset + p.axis.y._length);
  if (column) return column.link;
  const close = all.reduce((a, b) => (far(b) < far(a) ? b : a));
  return far(close) < 44 ? close.link : null;
}
const mouse = (run) => (e) => { if (e.pointerType == "mouse" && D) run(e); };
document.addEventListener("pointerover", mouse((e) => { const w = wordUnder(e); if (w) point(linkOfWord(w), w); }));
document.addEventListener("pointerout", mouse((e) => { if (wordUnder(e)) point(null); }));
// true: before Plotly gets it, because Plotly keeps the events of a drag to itself
document.addEventListener("pointerdown", mouse((e) => { const box = boxOf(e); if (box && !e.button) brush = { box, link: hovered, x: e.clientX, y: e.clientY, words: null }; }), true);
document.addEventListener("pointermove", mouse((e) => {
  if (!brush || Math.hypot(e.clientX - brush.x, e.clientY - brush.y) < 5) return;
  const words = brushed(brush, e);
  if (!words) return;
  brush.words = words;
  words.length ? show(manyWords(words), brush.box) : wipe();
  if (["words", "cloud"].includes(brush.box.id) || plots.get(brush.box).kind == "area") return;
  const frame = document.querySelector(".brush") ?? document.body.appendChild(Object.assign(document.createElement("div"), { className: "brush" }));
  Object.assign(frame.style, { left: Math.min(e.clientX, brush.x) + "px", top: Math.min(e.clientY, brush.y) + "px", width: Math.abs(e.clientX - brush.x) + "px", height: Math.abs(e.clientY - brush.y) + "px" });
}), true);
document.addEventListener("pointerup", mouse(() => {
  if (!brush) return;
  const { words, link, box } = brush;
  brush = null;
  document.querySelector(".brush")?.remove();
  if (words) keep(words.length ? manyWords(words) : null, box); // a drag
  else keep(link ? target(link) : null, box); // a click on a point or word, or on an empty spot
}), true);
document.addEventListener("click", (e) => {
  if (e.pointerType == "mouse" || !e.pointerType || !D) return;
  const w = wordUnder(e), box = boxOf(e);
  if (w) keep(target(linkOfWord(w)), w);
  else if (box && plots.has(box)) { const link = nearest(box, e); keep(link ? target(link) : null, box); }
});
$("picked").onclick = () => keep(null);

/* ---- Keyboard: Tab goes to a view, arrows move, Shift and arrows select more, Enter keeps, Escape clears */
const STEP = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1, PageDown: 10, PageUp: -10, Home: -1e9, End: 1e9 };
const linksIn = (box) => (box.id == "words" || plots.get(box)?.kind == "area" ? range(1, D.n) : box.id == "cloud" ? [...box.querySelectorAll(".w")].map(linkOfWord) : plots.get(box).links.map((l) => l.link));
document.addEventListener("keydown", (e) => {
  if (e.key == "Escape" && kept) { e.stopPropagation(); return keep(null); } // the next Escape closes full screen
  const box = e.target;
  if (!D || !box.matches?.("#words, #cloud, .plot[data-linked]")) return;
  if (STEP[e.key]) {
    const links = linksIn(box), at = Math.max(0, Math.min((box.at ?? (STEP[e.key] > 0 ? -1 : links.length)) + STEP[e.key], links.length - 1));
    box.from = e.shiftKey ? box.from ?? box.at ?? at : null;
    box.at = at;
    if (kept) keep(null);
    const a = links[box.from ?? at], b = links[at];
    box.shown = typeof a == "number" && typeof b == "number" ? manyWords(range(a, b)) : target(b);
    show(box.shown);
    $("spoken").textContent = inWords(box.shown);
  } else if (["Enter", " "].includes(e.key) && box.shown) keep(box.shown);
  else return;
  e.preventDefault();
}, true);
document.addEventListener("focusout", (e) => { if (e.target.shown) { e.target.shown = null; if (!kept) wipe(); } });
