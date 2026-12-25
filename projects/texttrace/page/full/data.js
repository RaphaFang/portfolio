/* Everything the views need to know about one text, worked out from the answer of /api/texttrace/read. */
const { taskName, modelName } = TextTrace;
export const NAMES = { human: "Human", ai: "AI", ...taskName, ...modelName };
export const pct = (v) => (v > 0 && v < 0.005 ? "<1%" : v < 1 && v > 0.995 ? ">99%" : Math.round(v * 100) + "%");
export const clean = (w) => w.toLowerCase().replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, "");
export const esc = (s) => String(s).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt()};`);
export const best = (row) => row.indexOf(Math.max(...row));

/* The answer after every word: one row per word read, one column per name */
const path = (kind, names, rows) => {
  const lead = rows.map(best);
  return { kind, names, rows, lead, last: rows.at(-1) };
};

/* Where a new answer takes the lead. It must stay first for 3 words, to hide flicker. */
export const turns = ({ lead, names }, stay = 3) => {
  const found = [];
  for (let a = 0, b; a < lead.length; a = b) {
    for (b = a; b < lead.length && lead[b] == lead[a]; ) b++;
    if ((b - a >= stay || b == lead.length) && found.at(-1)?.name != names[lead[a]]) found.push({ word: a + 1, name: names[lead[a]] });
  }
  return found.slice(1); // the first leader is not a change
};

export function understand(answer) {
  const { words, push, ai, tasks, models, order, part } = answer;
  const paths = {
    verdict: path("verdict", ["human", "ai"], ai.map((p) => [1 - p, p])),
    task: path("task", ["human", ...order.tasks], tasks.map((row, i) => [1 - ai[i], ...row])),
    model: path("model", order.models, models),
  };
  const sums = new Map(), uses = new Map();
  words.forEach((w, i) => {
    const c = clean(w);
    if (c) sums.set(c, (sums.get(c) || 0) + push[i]), uses.set(c, (uses.get(c) || 0) + 1);
  });
  const ranked = [...sums].sort((a, b) => a[1] - b[1]);
  return {
    ...answer, paths, sums, uses, n: words.length, part,
    clean: words.map(clean),
    isAi: ai.at(-1) >= 0.5,
    task: order.tasks[best(tasks.at(-1))],
    model: order.models[best(models.at(-1))],
    strongest: (k) => ({ human: ranked.filter((x) => x[1] < 0).slice(0, k), ai: ranked.filter((x) => x[1] > 0).reverse().slice(0, k) }),
    /* "task:polish" → the words after which polish was first. If it never was, the one word where it came closest. */
    wordsAhead(link) {
      const [kind, name] = link.split(":"), p = paths[kind], j = p.names.indexOf(name);
      const first = p.lead.flatMap((k, i) => (k == j ? [i + 1] : []));
      return first.length ? { words: first } : { words: [best(p.rows.map((r) => r[j])) + 1], never: true };
    },
    aheadAt: (word) => Object.values(paths).map((p) => `${p.kind}:${p.names[p.lead[word - 1]]}`),
    /* The words just read, for the boxes beside the mouse */
    justRead: (word, k = 8) => (word > k ? "… " : "") + esc(words.slice(Math.max(0, word - k), word).join(" ")),
  };
}
