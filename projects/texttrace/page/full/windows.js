/* Places the windows: grid, dragging, resizing, full screen and the information box.
   The behaviour comes from windows.js in TextTrace (MIT, see LICENSE). On a small screen the windows are a plain list. */
const GAP = 12, MIN_W = 280, MIN_H = 220, LEAST_W = 250, LEAST_H = 280;
const roomy = matchMedia("(min-width:1000px) and (min-height:600px)");
const clamp = (v, low, high) => Math.max(low, Math.min(v, high));

export function makeWindows(canvas, bar, views, { open, changed }) {
  const state = { open: new Set(open), hidden: new Set(), layouts: {}, boxes: {}, full: null }, wins = {}, buttons = {};
  const X = '<svg class="i" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>', INFO = '<svg class="i" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.500v.1"/></svg>', FULL = '<svg class="i" viewBox="0 0 24 24"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>';
  for (const [name, v] of Object.entries(views)) {
    const w = (wins[name] = document.createElement("section"));
    w.className = "win"; w.dataset.win = name; w.hidden = true; w.setAttribute("aria-label", v.title);
    w.innerHTML = `<header><h2>${v.title}</h2><button type="button" data-do="info" aria-expanded="false" aria-label="About this view">${INFO}</button><button type="button" data-do="full" aria-pressed="false" aria-label="Full screen">${FULL}</button><button type="button" data-do="close" aria-label="Close ${v.title}">${X}</button></header>
      <div class="view">${v.html}</div><div class="info" hidden tabindex="0" role="region" aria-label="About this view"><h3>What you see</h3><p>${v.see}</p><h3>How it is calculated</h3><ul class="points">${v.how.map((t) => `<li>${t}</li>`).join("")}</ul><h3>Try it</h3><p>${v.tip}</p></div>
      ${["n", "e", "s", "w", "ne", "se", "sw", "nw"].map((e) => `<i class="edge" data-edge="${e}"></i>`).join("")}`;
    canvas.append(w);
    const b = (buttons[name] = Object.assign(document.createElement("button"), { type: "button", textContent: v.short, onclick: () => toggle(name) }));
    bar.querySelector("[data-views]").append(b);
  }
  const shown = () => Object.keys(views).filter((n) => state.open.has(n) && !state.hidden.has(n));

  /* Up to 2 windows: below each other. More: two rows, or more rows if they would become too small. Then the canvas scrolls.
     Places are parts of the canvas, so they fit any screen. */
  function grid(names) {
    const n = names.length, W = canvas.clientWidth, H = canvas.clientHeight, most = Math.max(1, Math.floor((W + GAP) / (LEAST_W + GAP)));
    const rows = n < 3 ? n : Math.max(2, Math.ceil(n / most)), h = Math.max(LEAST_H, (H - GAP * (rows - 1)) / rows), out = {};
    for (let r = 0, i = 0; r < rows; r++) {
      const cols = Math.ceil((n - i) / (rows - r)), w = (W - GAP * (cols - 1)) / cols;
      for (let c = 0; c < cols; c++, i++) out[names[i]] = { left: (c * (w + GAP)) / W, top: (r * (h + GAP)) / H, width: w / W, height: h / H };
    }
    return out;
  }
  const depth = () => Math.max(1, ...shown().map((n) => state.boxes[n].top + state.boxes[n].height));
  function place() {
    for (const name of shown()) {
      const w = wins[name], full = state.full == name;
      w.classList.toggle("full", full);
      for (const side of ["left", "top", "width", "height"]) w.style[side] = roomy.matches && !full ? 100 * state.boxes[name][side] + "%" : "";
    }
  }
  function layout() {
    const names = shown();
    if (!names.includes(state.full)) state.full = null;
    for (const [name, w] of Object.entries(wins)) {
      w.hidden = !names.includes(name);
      buttons[name].setAttribute("aria-pressed", names.includes(name));
      buttons[name].disabled = state.hidden.has(name);
      buttons[name].title = state.hidden.has(name) ? "Only for AI texts. This text reads as human." : views[name].title;
      w.querySelector("[data-do=full]").setAttribute("aria-pressed", state.full == name);
    }
    canvas.querySelector(".none").hidden = names.length > 0;
    if (roomy.matches) state.boxes = state.layouts[names] ??= grid(names); // each set of open windows keeps its own places
    if (state.full) canvas.scrollTop = 0;
    canvas.style.overflowY = state.full ? "hidden" : "";
    place();
    changed(names);
  }
  const toFront = (w) => { w.style.zIndex = 1 + Math.max(0, ...Object.values(wins).map((x) => +x.style.zIndex)); };
  const info = (name, on) => { const w = wins[name]; w.querySelector(".info").hidden = !on; w.querySelector("[data-do=info]").setAttribute("aria-expanded", on); w.classList.toggle("told", on); };
  function toggle(name) { state.open.has(name) ? state.open.delete(name) : (state.open.add(name), toFront(wins[name])); layout(); if (!roomy.matches && state.open.has(name)) wins[name].scrollIntoView({ block: "start" }); }
  function full(name) { if (state.full) info(state.full, false); state.full = state.full == name ? null : name; if (state.full) info(name, true); layout(); } // full screen also shows the information

  canvas.addEventListener("click", (e) => {
    const b = e.target.closest("[data-do]"), name = e.target.closest(".win")?.dataset.win;
    if (!b) return;
    if (b.dataset.do == "close") { state.open.delete(name); info(name, false); layout(); buttons[name].focus(); }
    else if (b.dataset.do == "full") full(name);
    else info(name, wins[name].querySelector(".info").hidden);
  });
  canvas.addEventListener("dblclick", (e) => { if (roomy.matches && e.target.closest(".win>header") && !e.target.closest("button")) full(e.target.closest(".win").dataset.win); });
  bar.addEventListener("click", (e) => {
    const what = e.target.closest("[data-all]")?.dataset.all;
    if (!what) return;
    if (what == "open") state.open = new Set(Object.keys(views));
    if (what == "close") state.open.clear();
    Object.keys(views).forEach((n) => info(n, false));
    state.full = null; state.layouts = {};
    layout();
  });
  document.addEventListener("keydown", (e) => { if (e.key == "Escape" && state.full) full(state.full); });

  /* Dragging by the title, and resizing by the edges */
  const stretch = (start, size, edge, d, min, end = 1) => {
    if (!edge) return [start, size];
    if (edge > 0) return [start, clamp(size + d, min, end - start)];
    const moved = clamp(start + d, 0, start + size - min);
    return [moved, start + size - moved];
  };
  canvas.addEventListener("pointerdown", (e) => {
    const w = e.target.closest(".win");
    if (!w || !roomy.matches) return;
    toFront(w);
    const name = w.dataset.win, edge = e.target.dataset.edge, W = canvas.clientWidth, H = canvas.clientHeight, deep = depth();
    if (state.full || e.button || !(edge || (e.target.closest("header") && !e.target.closest("button")))) return;
    e.preventDefault();
    const old = state.boxes[name], grip = e.target;
    grip.setPointerCapture(e.pointerId);
    const move = (now) => {
      const dx = (now.clientX - e.clientX) / W, dy = (now.clientY - e.clientY) / H;
      if (edge) {
        const [left, width] = stretch(old.left, old.width, edge.includes("w") ? -1 : edge.includes("e") ? 1 : 0, dx, MIN_W / W);
        const [top, height] = stretch(old.top, old.height, edge.includes("n") ? -1 : edge.includes("s") ? 1 : 0, dy, MIN_H / H, deep);
        state.boxes[name] = { left, top, width, height };
      } else state.boxes[name] = { ...old, left: clamp(old.left + dx, 0, 1 - 80 / W), top: clamp(old.top + dy, 0, deep - 40 / H) }; // the title stays on the screen
      place();
    };
    grip.addEventListener("pointermove", move);
    const stop = () => grip.removeEventListener("pointermove", move);
    grip.addEventListener("pointerup", stop, { once: true });
    grip.addEventListener("pointercancel", stop, { once: true });
  });
  roomy.addEventListener("change", layout);
  return { wins, shown, layout, hide(names) { state.hidden = new Set(names); layout(); } };
}
