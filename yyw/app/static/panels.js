"use strict";
/* The parts of the project pages that you can operate. Each panel is a <div data-panel="name">. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const read = id => JSON.parse($("#" + id).textContent), num = n => n.toLocaleString("en-US");

  /* rows: [label, share from 0 to 1, text, highlighted] */
  function bars(box, rows) {
    while (box.children.length > rows.length) box.lastChild.remove();
    rows.forEach(([label, share, text, hot], i) => {
      let row = box.children[i];
      if (!row) { box.insertAdjacentHTML("beforeend", '<div class="meter"><span></span><div class="bar"><i style="width:0"></i></div><span class="num"></span></div>'); row = box.lastChild; row.offsetWidth; }
      row.classList.toggle("hot", !!hot);
      row.firstChild.textContent = label; $("i", row).style.width = share * 100 + "%"; row.lastChild.textContent = text;
    });
  }
  /* values: numbers, tips: one text each, kind: class for each column */
  function columns(box, values, tips, kind = () => "") {
    const top = Math.max(...values);
    if (!box.children.length) box.innerHTML = values.map((_, i) => `<i class="${kind(i)}"><b style="height:0"></b></i>`).join("");
    box.offsetWidth;
    values.forEach((v, i) => { const c = box.children[i]; c.className = kind(i); c.dataset.tip = tips[i]; c.firstChild.style.height = v / top * 100 + "%"; });
  }
  function table(box, head, rows) {
    box.replaceChildren();
    [head, ...rows].forEach((cells, r) => { const tr = box.insertRow(); cells.forEach(c => { const td = document.createElement(r ? "td" : "th"); td.textContent = c; tr.append(td); }); });
  }
  /* Buttons with data-choice: returns the picked values and calls back on every change */
  function choices(panel, change) {
    const picked = {};
    $$("[data-choice]", panel).forEach(b => {
      if (b.getAttribute("aria-pressed") === "true") picked[b.dataset.choice] = b.value;
      b.addEventListener("click", () => {
        picked[b.dataset.choice] = b.value;
        $$(`[data-choice="${b.dataset.choice}"]`, panel).forEach(x => x.setAttribute("aria-pressed", x === b));
        change(picked);
      });
    });
    return picked;
  }
  const fill = s => s.style.setProperty("--p", (s.value - s.min) / (s.max - s.min) * 100 + "%");
  const set = (panel, name, text) => { $(`[data-out="${name}"]`, panel).textContent = text; };

  const panels = {
    visibility(panel) {
      let latest = 0;
      const show = d => {
        set(panel, "per", d.per_answer.toFixed(1)); set(panel, "different", d.different); set(panel, "case", `${d.case} of ${d.answers}`);
        bars($(".bars", panel), d.top.map(c => [c.name, c.answers / d.answers, Math.round(c.answers / d.answers * 100) + "%"]));
      };
      choices(panel, async picked => {
        const turn = ++latest, note = $("[data-out=note]", panel);
        try {
          const res = await fetch("/api/visibility?" + new URLSearchParams(picked));
          if (!res.ok) throw new Error(res.status);
          const d = await res.json();
          if (turn === latest) { show(d); note.hidden = true; }
        } catch { if (turn === latest) note.hidden = false; }
      });
      show(read("start"));
    },

    limits(panel) {
      const {limits} = read("pcards"), slider = $("input", panel), money = n => "$" + num(n);
      const text = {single: ["purchases above the limit", 5000], month: ["times a person spent more in a month", 10000], year: ["people spent more in the year", 50000]};
      let key = "single";
      const show = () => {
        const list = limits[key], i = +slider.value, [words, rule] = text[key];
        fill(slider);
        set(panel, "limit", money(list[i][0]) + (list[i][0] === rule ? ", the real rule" : ""));
        slider.setAttribute("aria-valuetext", money(list[i][0]));
        set(panel, "count", num(list[i][1])); set(panel, "words", words);
        set(panel, "from", money(list[0][0])); set(panel, "to", money(list.at(-1)[0]));
        columns($(".columns", panel), list.map(x => x[1]), list.map(x => `Limit ${money(x[0])}: ${num(x[1])}`), j => j === i ? "hot" : "dim");
        table($("table", panel), ["Limit", "Above it"], list.map(x => [money(x[0]), num(x[1])]));
      };
      const start = () => { slider.max = limits[key].length - 1; slider.value = limits[key].findIndex(x => x[0] === text[key][1]); show(); };
      choices(panel, p => { key = p.kind; start(); });
      slider.addEventListener("input", show);
      start();
    },

    charging(panel) {
      const {views} = read("ev"), bands = ["5 to 15 min", "16 to 30 min", "31 to 45 min", "46 to 60 min", "Over 60 min"];
      const range = i => i === 19 ? "95 to 100%" : `${i * 5} to ${i * 5 + 5}%`, group = i => i < 4 ? "nearly empty" : i < 12 ? "routine" : "top-up";
      const top = Math.max(...Object.values(views).flatMap(v => v.stays));
      const show = ({sessions}) => {
        const v = views[sessions];
        set(panel, "n", num(v.sessions)); set(panel, "kwh", v.kwh + " kWh"); set(panel, "power", `${v.given} of ${v.asked}`);
        columns($(".columns", panel), v.arrival, v.arrival.map((n, i) => `${n} cars with ${range(i)}: ${group(i)}`), i => i < 4 ? "hot" : i < 12 ? "" : "dim");
        bars($(".bars", panel), v.stays.map((k, i) => [bands[i], k / top, k.toFixed(1) + " kWh"]));
        table($("table", panel), ["Battery on arrival", "Cars"], v.arrival.map((n, i) => [range(i), n]));
      };
      show(choices(panel, show));
    },

    drivers(panel) {
      const {outcomes} = read("bank"), box = $(".bars", panel);
      const show = ({outcome}) => {
        const o = outcomes[outcome];
        bars(box, o.drivers.map((d, i) => [d.name, d.effect / .45, d.effect.toFixed(2), i === 0]));
        [...box.children].forEach((row, i) => { row.dataset.tip = `Between ${o.drivers[i].low.toFixed(2)} and ${o.drivers[i].high.toFixed(2)}, with 95% confidence`; });
        set(panel, "r2", Math.round(o.r2 * 100) + "%"); set(panel, "what", outcome);
      };
      show(choices(panel, show));
    },

    tenure(panel) {
      const {lines} = read("bank"), slider = $("input", panel), svg = $("svg", panel);
      const X = v => 34 + (v - 1) / 4 * 556, Y = v => 250 - (v - 1) / 4 * 230, at = ([a, b], v) => a + b * v;
      const show = () => {
        const v = +slider.value; fill(slider);
        set(panel, "score", v.toFixed(1)); set(panel, "new", at(lines.new, v).toFixed(1)); set(panel, "regular", at(lines.regular, v).toFixed(1));
        $("[data-line=at]", svg).setAttribute("d", `M${X(v)} 20V250`);
        for (const k of ["new", "regular"]) { const c = $(`[data-dot=${k}]`, svg); c.setAttribute("cx", X(v)); c.setAttribute("cy", Y(at(lines[k], v))); }
      };
      for (const k of ["new", "regular"]) $(`[data-line=${k}]`, svg).setAttribute("d", `M${X(1)} ${Y(at(lines[k], 1))}L${X(5)} ${Y(at(lines[k], 5))}`);
      slider.addEventListener("input", show);
      show();
    },

    statements(panel) {
      const {n, agree} = read("hair");
      const titles = {others: "I would choose green hair products because…", product: "When I choose hair products, I want…", ease: "I would choose green hair products because…", buy: "I intend to buy green hair products…"};
      const show = ({group}) => {
        const rows = agree[group], most = Math.max(...rows.map(r => r[1]));
        set(panel, "title", titles[group]);
        bars($(".bars", panel), rows.map(([name, count]) => [name, count / n, Math.round(count / n * 100) + "%", count === most]));
        [...$(".bars", panel).children].forEach((row, i) => { row.dataset.tip = `${rows[i][1]} of ${n} people`; });
      };
      show(choices(panel, show));
    },

    intention(panel) {
      const {model} = read("hair"), sliders = $$("input", panel);
      const show = () => {
        let buy = model.Intercept;
        for (const s of sliders) { fill(s); set(panel, s.name, (+s.value).toFixed(1)); buy += model[s.name] * s.value; }
        set(panel, "buy", buy.toFixed(1));
      };
      sliders.forEach(s => s.addEventListener("input", show));
      show();
    },
  };
  $$("[data-panel]").forEach(p => panels[p.dataset.panel](p));
})();
