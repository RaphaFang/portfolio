/* What Siyu's dots (/shared/hero.js) need to know: `projects` with a name for each id, and `covers` with a drawing and a caption. */
const {projects, covers} = (() => {
  const list = JSON.parse(document.getElementById("shapes").textContent), covers = {};
  /* The word "menu" in four languages, drawn off screen and read back as dots. It is made when it is needed, because the letters have to be there. */
  const words = () => {
    const c = Object.assign(document.createElement("canvas"), {width: 480, height: 290}), g = c.getContext("2d", {willReadFrequently: true}), out = [];
    g.font = "700 84px Inter,system-ui,sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
    [["Menu", 122, 82], ["菜单", 362, 82], ["Меню", 122, 208], ["قائمة", 362, 204]].forEach(([t, x, y]) => g.fillText(t, x, y));
    const px = g.getImageData(0, 0, 480, 290).data;
    for (let y = 0; y < 290; y += 4.5) for (let x = 0; x < 480; x += 4.5) if (px[(Math.floor(y) * 480 + Math.floor(x)) * 4 + 3] > 130) out.push(`<circle cx="${x}" cy="${y}" r="1.7"/>`);
    return `<svg viewBox="0 0 480 290">${out.join("")}</svg>`;
  };
  list.forEach(p => Object.defineProperty(covers, p.id, {get: () => [p.words ? words() : p.svg, p.caption]}));
  return {projects: list, covers};
})();
