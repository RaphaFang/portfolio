/* The dots at the top of the home page. One set of dots takes the shape of whichever project
   you point at. The shapes are read from the same pictures as the cards (covers.js). */
{
  const $ = (i) => document.getElementById(i),
    R = document.documentElement,
    canvas = $("dots"),
    g = canvas.getContext("2d"),
    words = [...document.querySelectorAll("[data-dots]")],
    calm = Glass.calm;
  let W = 0,
    H = 0,
    dots = [],
    shapes = {},
    now = words[0].dataset.dots,
    colour = {},
    running = false,
    last = 0,
    mouse = null;

  /* Where the dots go: read each picture once, then fit it to the canvas */
  const VW = 480,
    VH = 290,
    bench = document.body.appendChild(document.createElement("div"));
  bench.style.cssText =
    "position:absolute;width:480px;visibility:hidden;pointer-events:none;left:0;top:0;height:0;overflow:hidden";
  const along = (el, n) => {
    const len = el.getTotalLength();
    return Array.from({ length: n }, (_, i) =>
      el.getPointAtLength((len * (i + 0.5)) / n),
    );
  };
  const word = (text) => {
    const c = document.createElement("canvas"),
      q = c.getContext("2d"),
      out = [];
    c.width = VW;
    c.height = VH;
    q.font = "700 98px Inter,system-ui,sans-serif";
    q.fillText(text, 282, 182);
    const px = q.getImageData(0, 0, VW, VH).data;
    for(let y=0;y<VH;y+=5)
      for(let x=0;x<VW;x+=5)
        if (px[(y * VW + x) * 4 + 3] > 140) out.push([x, y]);
    return out;
  };
  const shape = (id) => {
    bench.innerHTML = covers[id][2] || covers[id][0];
    const svg = bench.firstChild,
      all = (c) => [...svg.querySelectorAll("." + c)],
      wide = !!all("line").length;
    const s = Math.min(W / VW, H / VH),
      sx = wide ? W / VW : s,
      sy = wide ? H / VH : s,
      ox = (W - VW * sx) / 2,
      oy = (H - VH * sy) / 2,
      out = [],
      unit = Math.min(1.5, s);
    const put = (x, y, r, c, a = 1) =>
      out.push({ x: ox + x * sx, y: oy + y * sy, r, c, a });
    all("area").forEach((el) => {
      const step = 14,
        p = svg.createSVGPoint();
      for (let y = step / 2; y < H; y += step)
        for (let x = step / 2; x < W; x += step) {
          p.x = (x - ox) / sx;
          p.y = (y - oy) / sy;
          if (el.isPointInFill(p)) put(p.x, p.y, 1.4, "blue", 0.42);
        }
    });
    all("sheet").forEach((el) =>
      along(el, 130).forEach((p) => put(p.x, p.y, 1.2, "grey", 0.9)),
    );
    all("thin").forEach((el) =>
      along(el, Math.round(el.getTotalLength() / 9)).forEach((p) =>
        put(p.x, p.y, 1.2, "grey", 0.9),
      ),
    );
    all("line").forEach((el) =>
      along(el, Math.round(Math.min(420, W / 2))).forEach((p) =>
        put(p.x, p.y, 1.9, "blue"),
      ),
    );
    all("ticks").forEach((el) =>
      along(el, 520).forEach((p) => put(p.x, p.y, 1.2, "orange")),
    );
    svg.querySelectorAll("rect.grey,rect.hot,rect.mark").forEach((el) => {
      const x = +el.getAttribute("x"),
        y = +el.getAttribute("y") + 4,
        w = +el.getAttribute("width"),
        c = el.classList.contains("hot")
          ? "blue"
          : el.classList.contains("mark")
            ? "orange"
            : "grey";
      for (let i = 0; i < w; i += 7)
        for (const d of c == "grey" ? [0] : [-3, 3])
          put(x + i, y + d, c == "grey" ? 2 : 2.3, c);
    });
    svg.querySelectorAll("circle").forEach((el) => {
      const c = el.classList;
      put(
        +el.getAttribute("cx"),
        +el.getAttribute("cy"),
        el.getAttribute("r") * (c.contains("mark") ? 1 : 0.95 * unit),
        c.contains("mark") ? "orange" : c.contains("grey") ? "grey" : "blue",
      );
    });
    all("big").forEach((el) =>
      word(el.textContent).forEach(([x, y]) => put(x,y,1.9,'ink')),
    );
    return out;
  };
  /* Every shape gets the same number of dots, sorted from left to right so that they flow. Spare dots hide behind a visible one. */
  const measure = () => {
    W = canvas.clientWidth;
    H = canvas.clientHeight;
    if (!W || !H) return;
    const d = Math.min(2, devicePixelRatio || 1);
    canvas.width = W * d;
    canvas.height = H * d;
    g.setTransform(d, 0, 0, d, 0, 0);
    shapes = {};
    words.forEach((w) => (shapes[w.dataset.dots] = shape(w.dataset.dots)));
    bench.replaceChildren();
    const n = Math.max(...Object.values(shapes).map((s) => s.length));
    for (const s of Object.values(shapes)) {
      const real = s.length;
      for (let i = real; i < n; i++) {
        const o = s[Math.floor(((i - real) * real) / (n - real))];
        s.push({ ...o, r: 0, a: 0 });
      }
      s.forEach((p) => (p.k = p.x + Math.random() * 60));
      s.sort((a, b) => a.k - b.k);
    }
    const first = !dots.length;
    if (dots.length != n)
      dots = Array.from(
        { length: n },
        (_, i) =>
          dots[i] || {
            x: Math.random() * W,
            y: Math.random() * H,
            vx: 0,
            vy: 0,
            r: 0,
            a: 0,
            c: [...colour.grey],
            k: 70 + Math.random() * 70,
          },
      );
    if (!first || calm.matches) jump();
    else wake();
  };

  const paint = () => {
    const s = getComputedStyle(canvas);
    for (const [k, v] of [
      ["blue", "--c1"],
      ["orange", "--c2"],
      ["grey", "--c0"],
      ["ink", "--ink"],
    ]) {
      canvas.style.color = `var(${v})`;
      colour[k] = s.color
        .match(/[\d.]+/g)
        .slice(0, 3)
        .map(Number);
    }
  };
  /* A dot is white light: a red, a green and a blue one on top of each other. They come apart away from the point in focus,
     and a dot that moves leaves a streak, red in front and blue behind. On paper the same is done with three inks. */
  const LENS = 0.007,
    STREAK = 0.022,
    SPAN = [
      [-0.3, 1],
      [-0.65, 0.65],
      [-1, 0.3],
    ];
  const draw = () => {
    g.clearRect(0, 0, W, H);
    const ink = R.dataset.theme == "light",
      fx = mouse ? mouse.x : W / 2,
      fy = mouse ? mouse.y : H / 2;
    g.globalCompositeOperation = ink ? "multiply" : "lighter";
    g.lineCap = "round";
    for (const d of dots) {
      if (d.a < 0.02 || d.r < 0.1) continue;
      const lx = (d.x - fx) * LENS,
        ly = (d.y - fy) * LENS,
        fast = Math.hypot(d.vx, d.vy) * STREAK,
        most = fast > 60 ? (60 / fast) * STREAK : STREAK,
        mx = d.vx * most,
        my = d.vy * most;
      g.lineWidth = d.r * 2;
      for (let j = 0; j < 3; j++) {
        const c = ink ? [255, 255, 255] : [0, 0, 0],
          x = d.x + lx * (1 - j),
          y = d.y + ly * (1 - j),
          [from, to] = SPAN[j];
        c[j] = d.c[j] | 0;
        g.strokeStyle = `rgba(${c},${d.a})`;
        g.beginPath();
        g.moveTo(x + mx * from, y + my * from);
        g.lineTo(x + mx * to + 0.01, y + my * to);
        g.stroke();
      }
    }
  };
  const jump = () => {
    shapes[now].forEach((t, i) => {
      const d = dots[i];
      d.x = t.x;
      d.y = t.y;
      d.vx = d.vy = 0;
      d.r = t.r;
      d.a = t.a;
      d.c = [...colour[t.c]];
    });
    draw();
  };
  const REACH = 80;
  const tick = (time) => {
    let left = Math.min(0.05, (time - last) / 1000 || 0.016),
      moving = false;
    last = time;
    const s = shapes[now],
      ease = 1 - Math.exp(-left * 7);
    for (let i = 0; i < dots.length; i++) {
      const d = dots[i],
        t = s[i];
      let x = t.x,
        y = t.y;
      if (mouse) {
        const dx = x - mouse.x,
          dy = y - mouse.y,
          far = Math.hypot(dx, dy);
        if (far < REACH) {
          const push = ((REACH - far) * 0.55) / (far || 1);
          x += dx * push;
          y += dy * push;
        }
      }
      for (let q = left; q > 0; q -= 0.008) {
        const h = Math.min(q, 0.008),
          c = 1.7 * Math.sqrt(d.k);
        d.vx += (d.k * (x - d.x) - c * d.vx) * h;
        d.vy += (d.k * (y - d.y) - c * d.vy) * h;
        d.x += d.vx * h;
        d.y += d.vy * h;
      }
      const to = colour[t.c];
      d.r += (t.r - d.r) * ease;
      d.a += (t.a - d.a) * ease;
      for (let j = 0; j < 3; j++) d.c[j] += (to[j] - d.c[j]) * ease;
      if (
        !moving &&
        (Math.abs(x - d.x) + Math.abs(y - d.y) > 0.15 ||
          Math.abs(d.vx) + Math.abs(d.vy) > 1.5 ||
          Math.abs(t.a - d.a) > 0.01)
      )
        moving = true;
    }
    draw();
    if (moving) requestAnimationFrame(tick);
    else running = false;
  };
  const wake = () => {
    if (calm.matches) return jump();
    if (!running) {
      running = true;
      last = performance.now();
      requestAnimationFrame(tick);
    }
  };

  /* Pointing at a word, or reaching it with the keyboard, shows its project */
  const show = (id) => {
    now = id;
    words.forEach((w) => w.classList.toggle("on", w.dataset.dots == id));
    const p = projects.find((p) => p.id == id),
      a = $("dots-link");
    a.textContent = p.name;
    a.href = `/projects/${id}/`;
    $("dots-text").textContent = covers[id][3] || covers[id][1];
    if (shapes[id]) wake();
  };
  words.forEach((w) => {
    const id = w.dataset.dots;
    let touch = false;
    w.href = `/projects/${id}/`;
    w.addEventListener(
      "pointerenter",
      (e) => e.pointerType == "mouse" && show(id),
    );
    w.addEventListener("focus", () => w.matches(":focus-visible") && show(id));
    // On a touch screen the first tap shows the dots and the second one opens the project
    w.addEventListener(
      "pointerdown",
      (e) => (touch = e.pointerType != "mouse"),
    );
    w.addEventListener("click", (e) => {
      if (touch && now != id) {
        e.preventDefault();
        show(id);
      }
    });
  });
  canvas.addEventListener("pointermove", (e) => {
    if (e.pointerType != "mouse" || calm.matches) return;
    const b = canvas.getBoundingClientRect();
    mouse = { x: e.clientX - b.left, y: e.clientY - b.top };
    wake();
  });
  canvas.addEventListener("pointerleave", () => {
    mouse = null;
    wake();
  });

  /* The name is sharp where the pointer is */
  const name = document.querySelector(".lit");
  $("home").addEventListener("pointermove", (e) => {
    if (e.pointerType != "mouse" || calm.matches) return;
    const b = name.getBoundingClientRect();
    name.style.setProperty("--fx", ((e.clientX - b.left) / b.width) * 100 + "%");
  });

  paint();
  show(now);
  let size = "";
  // One picture has a word in it, so its letters must be there before the dots are measured
  const letters = document.fonts.load("700 98px Inter", "Yes").catch(() => {});
  new ResizeObserver(async () => {
    await letters;
    const s = canvas.clientWidth + "x" + canvas.clientHeight;
    if (s != size) {
      size = s;
      measure();
    }
  }).observe(canvas);
  new MutationObserver(() => {
    paint();
    dots.forEach((d, i) => {
      const t = shapes[now]?.[i];
      if (t) d.c = [...colour[t.c]];
    });
    draw();
  }).observe(R, { attributes: true, attributeFilter: ["data-theme"] });
}
