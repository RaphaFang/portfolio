/* The full version of TextTrace: reads a text once, then every view draws its part of the answer. */
import { NAMES, esc, pct, understand } from "./data.js";
import * as charts from "./charts.js";
import { bars, cloud } from "./cloud.js";
import * as links from "./links.js";
import { OPEN, VIEWS } from "./views.js";
import { makeWindows } from "./windows.js";

const $ = (id) => document.getElementById(id), all = (q) => document.querySelectorAll(q);
const calm = matchMedia("(prefers-reduced-motion:reduce)"), touch = matchMedia("(hover:none)");
const press = (key, value) => all(`[data-${key}]`).forEach((b) => b.setAttribute("aria-pressed", b.dataset[key] == value));
let D = null, truth = {}, run = 0, playing = 0, style = "cloud";
const ask = { question: "written", source: "", writer: "", picked: [] };
let T = null, asked = 0; // the test results on the screen

const W = makeWindows($("canvas"), $("bar"), VIEWS, { open: OPEN, changed: () => requestAnimationFrame(() => { drawAll(); results(); }) });
const plotOf = (name) => W.wins[name].querySelector(".plot");

/* ---- Views */
function put(name, fig) {
  const el = plotOf(name);
  if (!el.clientHeight) return;
  // Plotly takes its size from the box, so give it the size of now
  Object.assign(fig.layout, { width: el.clientWidth, height: el.clientHeight });
  Plotly.react(el, fig.data, fig.layout, { displayModeBar: false }).then(() => { if (el.dataset.kind) links.register(el, el.dataset.kind, fig.links); });
}
const DRAW = {
  words() {
    const box = $("cloud");
    if (!box.clientHeight) return;
    box.innerHTML = !D.sums.size ? '<p class="soft">This text has no words to weigh.</p>' : style == "cloud" ? cloud(D, box.clientWidth, box.clientHeight) : bars(D);
    note();
    links.refresh();
  },
  task() { $("a-task").innerHTML = answer(D.task, D.paths.task.last[1 + D.order.tasks.indexOf(D.task)]); put("task", charts.ruler(D, plotOf("task").clientWidth, plotOf("task").clientHeight)); },
  hexagon() { $("a-model").innerHTML = answer(D.model, Math.max(...D.paths.model.last)); put("hexagon", charts.hexagon(D)); },
  verdict() { $("k-verdict").innerHTML = key(["human", "ai"], D.paths.verdict); put("verdict", charts.area(D, "verdict")); },
  models() { const p = D.paths.model, share = (m) => p.last[p.names.indexOf(m)]; $("k-models").innerHTML = key([...p.names].sort((a, b) => share(b) - share(a)), p); put("models", charts.area(D, "model")); },
  accuracy() {
    if (!T) return;
    const mine = D && (ask.question == "written" || D.isAi) ? { said: said(), was: truth[ask.question] } : null, texts = T.texts.flat().reduce((a, b) => a + b, 0), c = mine ? T.cols.indexOf(mine.said) : -1;
    const called = c < 0 ? 0 : T.texts.reduce((s, r) => s + r[c], 0), good = c < 0 ? 0 : T.texts.reduce((s, r, i) => s + ((ask.question == "written" ? (T.rows[i] == "human") == (T.cols[c] == "human") : i == c) ? r[c] : 0), 0);
    $("right").innerHTML = texts ? `<div><b>${pct(T.right)}</b><span>right on ${texts.toLocaleString("en")} texts</span></div>` + (called ? `<div><b>${pct(good / called)}</b><span>right when it says ${NAMES[mine.said]}, as for your text</span></div>` : "") : '<p class="soft">There are no texts for this question in your choice.</p>';
    plotOf("accuracy").style.visibility = texts ? "" : "hidden";
    put("accuracy", charts.matrix(T, ask.question, mine));
  },
  explore() {
    if (!T) return;
    const n = T.texts.flat().reduce((a, b) => a + b, 0);
    $("chosen").innerHTML = `${n.toLocaleString("en")} texts${n ? `, ${((1 - T.right) * 100).toFixed(1)}% wrong` : ""}` + (ask.picked.length ? `. ${ask.picked.length > 3 ? `${ask.picked.length} groups chosen.` : ask.picked.map(esc).join(", ")} <button type="button" id="unpick">Show all</button>` : "");
    const el = plotOf("explore"), isNew = !el.on;
    el.style.visibility = T.sources.length ? "" : "hidden";
    put("explore", charts.wrong(T, ask.source, ask.picked, !touch.matches, el.clientWidth, el.clientHeight));
    if (!isNew || !el.on) return;
    const pick = (points, add) => { const now = new Set(points.map((p) => p.customdata).filter(Boolean)); if (!now.size) return; ask.picked = add ? [...ask.picked.filter((p) => !now.has(p)), ...[...now].filter((p) => !ask.picked.includes(p))] : [...now]; results(); };
    // Plotly sends no click after a tap, so find the bar or the year under the mouse or finger here
    let down = null;
    const hit = (e) => {
      const { xaxis: x, yaxis: y, xaxis2, yaxis2 } = el._fullLayout, r = el.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top;
      if (py < y._offset + y._length + 8) return T.sources[Math.round(x.p2l(px - x._offset))]?.source;
      const far = (g) => Math.hypot(xaxis2._offset + xaxis2.l2p(g.year) - px, yaxis2._offset + yaxis2.l2p(g.wrong / g.texts) - py), near = [...T.years].sort((a, b) => far(a) - far(b))[0];
      return near && far(near) < 24 ? `${near.source} ${near.year}` : null;
    };
    el.addEventListener("pointerdown", (e) => (down = e.button ? null : [e.clientX, e.clientY]), true);
    window.addEventListener("pointercancel", () => (down = null), true);
    window.addEventListener("pointerup", (e) => { const still = down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5, name = still && hit(e); down = null; if (name) pick([{ customdata: name }], true); }, true);
    el.on("plotly_selected", (e) => e?.range || e?.points?.length ? pick(e.points, false) : null);
  },
};
const said = () => (ask.question == "written" ? (D.isAi ? "ai" : "human") : D[ask.question]);
const answer = (name, share) => `<b style="color:${charts.readable(name)}">${NAMES[name]}</b> ${pct(share)}`;
const key = (names, p) => names.map((m) => `<span style="--k:${charts.colour(m)}">${NAMES[m]} ${pct(p.last[p.names.indexOf(m)])}</span>`).join("");
function draw(name) {
  const about = name == "accuracy" || name == "explore";
  W.wins[name].classList.toggle("empty", !about && !D);
  if (about || D) DRAW[name]();
}
const drawAll = () => W.shown().forEach(draw);

/* A window can change size at any time. Draw it again once it has its new size. */
const sizes = new WeakMap(), late = new Set();
const watch = new ResizeObserver((list) => {
  for (const { target: el } of list) {
    const s = el.clientWidth + "x" + el.clientHeight, name = el.closest(".win").dataset.win;
    if (sizes.get(el) != s && el.clientHeight) { sizes.set(el, s); late.add(name); }
  }
  if (late.size) requestAnimationFrame(() => { late.forEach(draw); late.clear(); });
});
Object.keys(VIEWS).forEach((n) => watch.observe(n == "words" ? $("cloud") : plotOf(n)));

/* ---- The words */
function note(word) {
  const v = word && D?.sums.get(word);
  $("word-note").textContent = v ? `“${word}” pushes towards ${v > 0 ? "AI" : "human"} by ${Math.abs(v).toFixed(2)}, used ${D.uses.get(word)} time${D.uses.get(word) == 1 ? "" : "s"}.` : "Point at or tap a word to see its push.";
}
$("cloud").addEventListener("pointerover", (e) => { const w = e.target.closest(".w"); if (w) note(w.dataset.word); });
$("cloud").addEventListener("pointerleave", () => note());
document.addEventListener("words", (e) => { const only = e.detail && new Set(e.detail.words.map((n) => D.clean[n - 1])); note(only?.size == 1 ? [...only][0] : ""); });
all("[data-style]").forEach((b) => (b.onclick = () => { press("style", (style = b.dataset.style)); if (D) draw("words"); }));

/* ---- The left side */
function result() {
  $("result").classList.toggle("empty", !D);
  if (!D) return;
  const p = D.ai.at(-1);
  $("pai").textContent = pct(p);
  $("fill").style.width = p * 100 + "%";
  $("say").textContent = (D.isAi ? "The detector thinks AI wrote it, or part of it." : "The detector thinks a person wrote it.") + (D.n < 50 ? " The text is short, so do not trust this answer." : "");
  $("facts").hidden = !D.isAi;
  $("f-task").textContent = `${NAMES[D.task]}, ${pct(D.paths.task.last[1 + D.order.tasks.indexOf(D.task)])}`;
  $("f-model").textContent = `${NAMES[D.model]}, ${pct(Math.max(...D.paths.model.last))}`;
}
function write() {
  const sorted = D.push.map(Math.abs).sort((a, b) => a - b), top = sorted[Math.floor(D.n * 0.95)] || 1;
  $("words").innerHTML = D.words.map((w, i) => `${D.breaks[i] > 1 ? "<br><br>" : D.breaks[i] ? "<br>" : i ? " " : ""}<span data-i="${i}" style="background:color-mix(in srgb,var(${D.push[i] > 0 ? "--c2" : "--c1"}) ${Math.round(Math.min(1, Math.abs(D.push[i]) / top) * (D.push[i] > 0 ? 46 : 34))}%,transparent)">${esc(w)}</span>`).join("")
    + (D.total > D.n ? ` <span class="soft">… The first ${D.n.toLocaleString("en")} of ${D.total.toLocaleString("en")} words were read.</span>` : "");
  $("words").scrollTop = 0;
  $("count").textContent = `${D.n.toLocaleString("en")} word${D.n == 1 ? "" : "s"}`;
  return [...$("words").querySelectorAll("[data-i]")];
}
const mode = (writing) => { $("form").hidden = !writing; $("shown").hidden = writing; };
function clear(message = "The answer appears here after you press “Read it”.") { stop(); run++; D = null; truth = {}; links.use(null, []); $("say").textContent = message; result(); W.hide([]); mode(true); }
async function scan(text, is = {}, about = "Your text.") {
  const me = ++run;
  stop();
  try {
    const r = await fetch("/api/texttrace/read", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) });
    if (!r.ok) throw 0;
    const got = await r.json();
    if (me != run) return;
    D = understand(got);
    truth = is;
    links.use(D, write());
    $("truth").textContent = about;
    mode(false);
    result();
    W.hide(D.isAi ? [] : Object.keys(VIEWS).filter((n) => VIEWS[n].ai)); // these two questions only make sense for AI texts
  } catch { if (me == run) { clear(); $("text").value = text; $("problem").textContent = "The detector is not available right now. Please try again in a moment."; } }
}
const pick = (id) => {
  press("pick", id);
  $("problem").textContent = "";
  if (id == "own") { clear(); $("text").focus(); return; }
  const p = TextTrace.picks[id];
  $("text").value = "";
  scan(p.text, p.is, p.truth);
};
all("[data-pick]").forEach((b) => (b.onclick = () => pick(b.dataset.pick)));
$("form").onsubmit = (e) => { e.preventDefault(); const t = $("text").value.trim(); $("problem").textContent = t ? "" : "Enter a text first."; t ? scan(t) : $("text").focus(); };
$("edit").onclick = () => { const t = D.text ?? D.words.map((w, i) => (D.breaks[i] > 1 ? "\n\n" : D.breaks[i] ? "\n" : i ? " " : "") + w).join(""), old = $("text").value; press("pick", "own"); clear(); $("text").value = old || t; $("text").focus(); };

/* ---- Play: read the text word by word, in all views */
function stop() { if (!playing) return; cancelAnimationFrame(playing); playing = 0; $("play").textContent = "Play"; links.step(0); if (D) draw("hexagon"); }
$("play").onclick = () => {
  if (playing || !D) return stop();
  const from = performance.now(), ms = Math.min(12000, Math.max(3000, D.n * 60));
  let last = 0;
  $("play").textContent = "Stop";
  const tick = (now) => {
    const n = Math.max(1, Math.ceil(Math.min(1, (now - from) / ms) * D.n));
    if (now - from > ms) return stop();
    if (n != last) {
      last = n;
      const { data } = charts.hexagon(D, n), k = [3, 4, 5];
      Plotly.restyle(plotOf("hexagon"), { x: k.map((i) => data[i].x), y: k.map((i) => data[i].y) }, k);
      Plotly.restyle(plotOf("hexagon"), { text: [data[2].text] }, [2]);
      Plotly.restyle(plotOf("hexagon"), { "marker.color": [data[5].marker.color] }, [5]);
      links.step(n);
    }
    playing = requestAnimationFrame(tick);
  };
  playing = requestAnimationFrame(tick);
};
$("play").hidden = calm.matches;

/* ---- The test results */
async function results() {
  const open = W.shown();
  if (!open.includes("accuracy") && !open.includes("explore")) return;
  const picked = open.includes("explore") ? ask : { question: ask.question, source: "", writer: "", picked: [] }; // a closed window does not filter
  const q = new URLSearchParams({ question: picked.question, source: picked.source, writer: picked.writer });
  picked.picked.forEach((p) => q.append("picked", p));
  const me = ++asked;
  try {
    const r = await fetch("/api/texttrace/tests?" + q);
    if (!r.ok) throw 0;
    const got = await r.json();
    if (me != asked) return;
    T = got;
    ["accuracy", "explore"].filter((n) => W.shown().includes(n)).forEach(draw);
  } catch { if (me == asked) $("right").innerHTML = $("chosen").innerHTML = "The test results are not available right now."; }
}
all("[data-question]").forEach((b) => (b.onclick = () => { press("question", (ask.question = b.dataset.question)); ask.picked = []; results(); }));
for (const name of ["source", "writer"]) $(name).onchange = () => { ask[name] = $(name).value; ask.picked = []; results(); };
$("source").insertAdjacentHTML("beforeend", ["ICLR", "NeurIPS", "Reddit posts", "Questions", "MIRAGE DIG", "MIRAGE SIG"].map((s) => `<option>${s}</option>`).join(""));
$("writer").insertAdjacentHTML("beforeend", ["human", ...charts.RING].map((s) => `<option value="${s}">${s == "human" ? "People" : NAMES[s]}</option>`).join(""));
document.addEventListener("click", (e) => { if (e.target.id == "unpick") { ask.picked = []; results(); } });

/* ---- Start */
charts.paint();
new MutationObserver(() => { charts.paint(); drawAll(); }).observe(document.documentElement, { attributeFilter: ["data-theme"] });
W.layout();
document.fonts.load("700 20px Inter").finally(() => pick("ai"));
