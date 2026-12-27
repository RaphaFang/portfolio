"""The drawing of each project for the dots at the top of the home page, and for the short list by technology.

The sizes and the class names are the ones that siyu/site/hero.js and siyu/site/index.html use.
"""
WIDTH, HEIGHT = 480, 290


def curve(values: list[float]) -> str:
    top, step = max(values), WIDTH / (len(values) - 1)
    line = "L".join(f"{i * step:.1f} {280 - v / top * 256:.1f}" for i, v in enumerate(values))
    return f'<path class="area" d="M0 284L{line}L{WIDTH} 284Z"/><path class="line" d="M{line}"/>'


def grid(rows: list[list[int]]) -> str:
    """One dot for each answer, big for yes, with a gap after every three rows."""
    cols, tall = len(rows[0]), len(rows) - 1 + (len(rows) / 3 - 1) * .8
    step = min((WIDTH - 12) / (cols - 1), (HEIGHT - 16) / tall)
    left, up = (WIDTH - step * (cols - 1)) / 2, (HEIGHT - step * tall) / 2
    return "".join(f'<circle cx="{left + c * step:.1f}" cy="{up + (r + r // 3 * .8) * step:.1f}" ' + ('r="4.6"/>' if on else 'class="grey" r="1.5"/>')
                   for r, row in enumerate(rows) for c, on in enumerate(row))


def draw(kind: str, values: list) -> str:
    # The word "menu" is only for the short list. static/covers.js draws the four languages for the dots.
    inside = curve(values) if kind == "curve" else grid(values) if kind == "grid" else '<text class="word" x="240" y="180" text-anchor="middle">菜单</text>'
    return f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" aria-hidden="true">{inside}</svg>'
