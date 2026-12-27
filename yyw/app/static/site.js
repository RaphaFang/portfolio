"use strict";
(() => {
  const all = (s, r = document) => [...r.querySelectorAll(s)], $ = id => document.getElementById(id), root = document.documentElement;
  const {S, spring, bend, calm} = Glass; // /shared/glass.js

  document.querySelector(".theme").addEventListener("click", e => switchTheme(e.currentTarget));
  $("print")?.addEventListener("click", () => print());

  /* Project list by topic, technology or year. The list on the left and the home page change together. */
  function sortBy(key) {
    all("[data-sort]").forEach(b => b.setAttribute("aria-pressed", b.dataset.sort === key));
    all("[data-sorted]").forEach(d => { d.hidden = d.dataset.sorted !== key; });
    try { sessionStorage.by = key; } catch {}
  }
  all("[data-sort]").forEach(b => b.addEventListener("click", () => sortBy(b.dataset.sort)));
  try { if (["tech", "year"].includes(sessionStorage.by)) sortBy(sessionStorage.by); } catch {}
  all(".side [aria-current=page]").find(a => a.offsetParent)?.scrollIntoView({block: "nearest"});

  const bar = document.querySelector(".tabs");
  if ($("lens")) homeBar();
  else { const fit = () => bend(bar, 10); fit(); addEventListener("resize", fit); }

  /* The bar on the home page: tap, or press and slide the lens. The same as in Siyu's site/home.js, so change both together. */
  function homeBar() {
    const btn = all("button", bar), lens = $("lens"), at = i => btn[i].offsetLeft, place = i => $(btn[i].dataset.t);
    let cur = 0, lock = 0, held = false, dragged = false, from = 0;
    const L = spring(S.bounce, s => { const q = Math.min(.22, Math.abs(s.v) / 5200); lens.style.transform = `translateX(${s.x}px) scale(${1 + q},${1 - q * .55})`; });
    const mark = i => {
      cur = i;
      btn.forEach((b, j) => j === i ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current"));
      if (!held) L.go(at(i));
      all("[data-side]").forEach(a => a.dataset.side === btn[i].dataset.t ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
    };
    const go = i => {
      lock = Date.now() + 900; mark(i);
      scrollTo({top: i ? place(i).getBoundingClientRect().top + scrollY - (innerWidth >= 820 ? 40 : 24) : 0, behavior: calm.matches ? "auto" : "smooth"});
    };
    const finger = e => { const r = bar.getBoundingClientRect(); return (e.clientX - r.left) * bar.offsetWidth / r.width - btn[0].offsetWidth / 2; };
    const near = x => btn.reduce((b, _, i) => Math.abs(at(i) - x) < Math.abs(at(b) - x) ? i : b, 0);
    bar.onpointerdown = e => { if (e.button) return; bar.setPointerCapture(e.pointerId); held = true; dragged = false; from = e.clientX; bar.classList.add("lift"); L.go(at(near(finger(e)))); };
    bar.onpointermove = e => { if (!held) return; if (Math.abs(e.clientX - from) > 5) dragged = true; if (dragged) L.go(Math.max(at(0) - 5, Math.min(at(btn.length - 1) + 5, finger(e)))); };
    bar.onpointerup = e => { if (!held) return; held = false; bar.classList.remove("lift"); go(near(finger(e))); };
    bar.onpointercancel = () => { held = false; bar.classList.remove("lift"); mark(cur); };
    btn.forEach((b, i) => { b.onclick = e => { if (e.detail === 0) go(i); }; }); // from the keyboard

    addEventListener("scroll", () => {
      if (Date.now() <= lock || held) return;
      let i = 0;
      btn.forEach((_, j) => { if (j && place(j).getBoundingClientRect().top < innerHeight * .45) i = j; });
      if (scrollY > 10 && innerHeight + scrollY >= root.scrollHeight - 4) i = btn.length - 1;
      if (i !== cur) mark(i);
    }, {passive: true});
    const fit = () => { lens.style.width = btn[0].offsetWidth + "px"; L.set(at(cur)); bend(bar, 10); };
    fit(); addEventListener("resize", fit);
    const start = btn.findIndex(b => "#" + b.dataset.t === location.hash);
    if (start > 0) go(start); else mark(0);
  }

  /* One tooltip for every chart mark that has data-tip. */
  const tip = Object.assign(document.createElement("div"), {className: "tip", hidden: true});
  document.body.append(tip);
  const hideTip = () => { tip.hidden = true; };
  document.addEventListener("pointerover", e => {
    const mark = e.target.closest?.("[data-tip]");
    if (!mark) return hideTip();
    tip.textContent = mark.dataset.tip;
    tip.hidden = false;
    const r = mark.getBoundingClientRect(), w = tip.offsetWidth;
    tip.style.left = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), innerWidth - w - 8) + "px";
    tip.style.top = Math.max(8, r.top - tip.offsetHeight - 8) + "px";
  });
  addEventListener("scroll", hideTip, {passive: true});
})();
