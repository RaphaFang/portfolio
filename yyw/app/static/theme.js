/* Runs before the page is drawn, so the right colours are there from the start. The same behaviour as Siyu's site/shared/shell.js. */
{
  const root = document.documentElement, dark = matchMedia("(prefers-color-scheme:dark)"), calm = matchMedia("(prefers-reduced-motion:reduce)");
  const saved = () => { try { return localStorage.theme; } catch {} };
  const set = t => { root.dataset.theme = t; document.querySelector(".theme")?.setAttribute("aria-label", t === "dark" ? "Switch to light mode" : "Switch to dark mode"); };
  const paint = () => set(saved() || (dark.matches ? "dark" : "light"));
  paint();
  dark.addEventListener("change", paint);
  addEventListener("storage", e => e.key === "theme" && paint());
  document.addEventListener("DOMContentLoaded", paint);

  /* The new theme opens as a circle from the middle of the button */
  let turn = 0;
  window.switchTheme = button => {
    const t = root.dataset.theme === "dark" ? "light" : "dark";
    try { localStorage.theme = t; } catch {}
    if (!document.startViewTransition || calm.matches) return set(t);
    const r = button.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, me = ++turn;
    const far = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    root.classList.add("swap");
    const change = document.startViewTransition(() => set(t));
    change.ready.then(() => root.animate({clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${far}px at ${x}px ${y}px)`]}, {duration: 650, easing: "cubic-bezier(.4,0,.2,1)", pseudoElement: "::view-transition-new(root)"})).catch(() => {});
    change.finished.catch(() => {}).then(() => me === turn && root.classList.remove("swap"));
  };
}
