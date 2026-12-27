/* The words that push hardest, as a cloud or as bars. The harder a word pushes, the larger it is. */
import { esc } from "./data.js";

const pen = document.createElement("canvas").getContext("2d");
const LOW = 13;

/* The largest word goes in the middle. Every next word follows a spiral until it finds a free place. */
export function cloud(D, W, H) {
  const { human, ai } = D.strongest(16), words = [...human, ...ai].map(([w, v]) => ({ w, v: Math.abs(v), ai: v > 0 })).sort((a, b) => b.v - a.v);
  for (let high = Math.min(56, W / 6, H / 4); ; high *= 0.92) {
    let size = high;
    const put = [];
    for (const [i, t] of words.entries()) {
      if (i) size *= 0.5 * (t.v / words[i - 1].v) + 0.5; // the size follows half of the difference in strength
      const s = Math.max(LOW, size);
      pen.font = `700 ${s}px Inter`;
      const w = pen.measureText(t.w).width + 8, h = s * 1.12;
      for (let a = 0; a < 260; a += 0.18) {
        const x = W / 2 + a * 1.25 * Math.cos(a) * (W / H) ** 0.5 - w / 2, y = H / 2 + a * 1.25 * Math.sin(a) * (H / W) ** 0.5 - h / 2;
        if (x < 0 || y < 0 || x + w > W || y + h > H || put.some((p) => x < p.x + p.w && p.x < x + w && y < p.y + p.h && p.y < y + h)) continue;
        put.push({ ...t, x, y, w, h, s, t: t.w });
        break;
      }
    }
    if (put.length == words.length || high < LOW + 1)
      return `<svg viewBox="0 0 ${W} ${H}" role="presentation">${put.map((p) => `<text class="w ${p.ai ? "ai" : "human"}" data-word="${esc(p.t)}" x="${(p.x + 4).toFixed(1)}" y="${(p.y + p.s * 0.92).toFixed(1)}" font-size="${p.s.toFixed(1)}">${esc(p.t)}</text>`).join("")}</svg>`;
  }
}

export function bars(D) {
  const sides = D.strongest(8), top = Math.max(...[...sides.human, ...sides.ai].map((x) => Math.abs(x[1])));
  const side = (name, title) => `<div class="side-${name}"><h3>${title}</h3>${sides[name].map(([w, v]) => `<div class="w ${name}" data-word="${esc(w)}"><i style="--len:${(Math.abs(v) / top).toFixed(3)}"></i><span>${esc(w)}</span></div>`).join("") || '<p class="soft">None</p>'}</div>`;
  return `<div class="bars">${side("human", "Human")}${side("ai", "AI")}</div>`;
}
