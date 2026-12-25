/* Only while choosing a layout for the first screen. Delete this file, its script tag and the layouts that were not chosen. */
{
  const top = document.getElementById("home"),
    want = new URLSearchParams(location.search).get("hero");
  document.head.insertAdjacentHTML(
    "beforeend",
    "<style>.options{position:absolute;z-index:6;top:16px;left:16px;width:150px}.options button{min-height:36px}@media(max-width:759px){.options{display:none}}@media(min-width:960px){.options{left:calc(248px + 20px);top:20px}}</style>",
  );
  document.body.insertAdjacentHTML(
    "beforeend",
    `<div class="seg on-bg options" role="group" aria-label="Layout of the first screen">${["a", "b", "c"].map((x) => `<button type="button" data-x="${x}">${x.toUpperCase()}</button>`).join("")}</div>`,
  );
  const buttons = [...document.querySelectorAll(".options button")];
  const pick = (x) => {
    top.dataset.hero = x;
    buttons.forEach((b) => b.setAttribute("aria-pressed", b.dataset.x == x));
  };
  buttons.forEach(
    (b) =>
      (b.onclick = () => {
        pick(b.dataset.x);
        history.replaceState(null, "", "?hero=" + b.dataset.x);
      }),
  );
  pick(/^[abc]$/.test(want) ? want : "a");
}
