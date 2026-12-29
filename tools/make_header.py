"""Generate the neon metro header (dark + light) as self-contained SVGs.
Text is outlined to paths so it renders identically on every machine."""
import sys
from html import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

F = "/usr/share/fonts/opentype/inter/"
FONTS = {
    "display": F + "InterDisplay-Bold.otf",
    "regular": F + "Inter-Regular.otf",
    "medium": F + "Inter-Medium.otf",
    "semibold": F + "Inter-SemiBold.otf",
    "mono": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
}
_cache = {}
def font(k):
    if k not in _cache:
        _cache[k] = TTFont(FONTS[k])
    return _cache[k]

def text_path(s, x, y, size, key, tracking=0.0, anchor="start"):
    f = font(key)
    gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
    hmtx = f["hmtx"]; sc = size / upm
    names = [cmap[ord(c)] for c in s]
    adv = [hmtx[n][0] * sc + tracking for n in names]
    width = sum(adv) - tracking
    if anchor == "end": x -= width
    elif anchor == "middle": x -= width / 2
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    cx = x
    for n, a in zip(names, adv):
        tp = TransformPen(pen, (sc, 0, 0, -sc, cx, y))
        gs[n].draw(tp)
        cx += a
    return pen.getCommands(), width

THEMES = {
    "dark": dict(
        bg0="#0b1124", bg1="#05070f", glow="#2a3f8f", glow_op=0.55,
        name="#f4f7ff", tag="#c9d3ea", muted="#7f8bab", chip_bg="#0e1830",
        chip_stroke="#2b3f63", chip_text="#7fd3f5", station_fill="#05070f",
        lines=["#5cc8f2", "#f5a961", "#5fe3a4", "#b892f8"],
        line_glow=True, grid="#ffffff", grid_op=0.035,
    ),
    "light": dict(
        bg0="#ffffff", bg1="#eef2fa", glow="#c7d6ff", glow_op=0.7,
        name="#0b1226", tag="#334160", muted="#5f6b88", chip_bg="#f3f6fc",
        chip_stroke="#c9d3e6", chip_text="#0a74a6", station_fill="#ffffff",
        lines=["#0a80c0", "#c2620f", "#0c8a57", "#7448dc"],
        line_glow=False, grid="#0b1226", grid_op=0.04,
    ),
}

W, H = 1280, 320
MOTTOS = [
    "Curiosity, quantified.",
    "Evidence is a place to stand.",
    "Data deserve both curiosity and doubt.",
    "Code is a way of seeing.",
    "Measure carefully. Question freely.",
    "Making the invisible intelligible.",
    "From sequence to understanding.",
    "Reading life through data.",
    "Two decades of research shape the workflows I build.",
    "I benchmark on public data so you can check my work.",
    "Try it on your data. Tell me what I missed.",
    "When a new tool improves the analysis, I add it to the workflow.",
    "When new data, methods or tools change my mind, I update the workflow.",
]
MOTTO_SLOT = 6.0
MOTTO_FADE = 0.45
WORKFLOWS = [
    ("BacFlux", "bacterial genomes"),
    ("FunFlux", "fungal genomes"),
    ("MetaFlux", "microbial communities"),
    ("TabFlux", "machine learning"),
]

def motto_style():
    cycle = len(MOTTOS) * MOTTO_SLOT
    return (
        f'.motto-line{{animation:motto-cycle {cycle:g}s linear infinite}}'
        '@keyframes motto-cycle{'
        f'0%{{opacity:0}}{MOTTO_FADE / cycle * 100:.8f}%{{opacity:1}}'
        f'{(MOTTO_SLOT - MOTTO_FADE) / cycle * 100:.8f}%{{opacity:1}}'
        f'{MOTTO_SLOT / cycle * 100:.8f}%{{opacity:0}}100%{{opacity:0}}}}'
        '@media (prefers-reduced-motion:reduce){'
        '.motto-line{animation:none!important;opacity:0!important}'
        '.motto-first{opacity:1!important}}'
    )

def motto_paths(t):
    cycle = len(MOTTOS) * MOTTO_SLOT
    left, baseline = 72, 50
    size, tracking = 27, 0.15
    max_width = 960 - left
    out = ['<g aria-hidden="true">']
    for i, line in enumerate(MOTTOS):
        d, width = text_path(line, left, baseline, size, "regular", tracking=tracking)
        if width > max_width:
            scale = max_width / width
            d, _ = text_path(line, left, baseline, size * scale, "regular", tracking=tracking * scale)
        # The first line is already fully visible when the image loads.
        delay = -((cycle + MOTTO_FADE - i * MOTTO_SLOT) % cycle)
        classes = "motto-line motto-first" if i == 0 else "motto-line"
        out.append(f'<path class="{classes}" data-motto="{escape(line, quote=True)}" '
                   f'd="{d}" fill="{t["chip_text"]}" opacity="{1 if i == 0 else 0}" '
                   f'style="animation-delay:{delay:.3f}s"/>')
    out.append('</g>')
    return "\n".join(out)

def build(theme):
    t = THEMES[theme]
    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">')
    a('<title id="t">Livio Antonielli</title>')
    a('<desc id="d">Curiosity, quantified. Rotating mottos on scientific curiosity and evidence. Open-source workflows for bacterial and fungal genomics, microbiome profiling and machine learning. Four metro lines branch out to BacFlux, FunFlux, MetaFlux and TabFlux.</desc>')
    a('<defs>')
    a(f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg0"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>')
    a(f'<radialGradient id="halo" cx="0.78" cy="0.45" r="0.5"><stop offset="0" stop-color="{t["glow"]}" stop-opacity="{t["glow_op"]}"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>')
    a('<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    a('<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>')
    a(f'<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["grid_op"]}" stroke-width="1"/></pattern>')
    a('</defs>')
    a('<style>.pulse{stroke-dasharray:14 900;animation:run 7s linear infinite}'
      '.p1{animation-delay:-1.7s}.p2{animation-delay:-3.4s}.p3{animation-delay:-5.1s}'
      '@keyframes run{from{stroke-dashoffset:914}to{stroke-dashoffset:0}}'
      '@media (prefers-reduced-motion:reduce){.pulse{animation:none;opacity:0}}'
      + motto_style() + '</style>')
    # background
    a(f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>')
    a(f'<rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>')
    a(f'<rect width="{W}" height="{H}" rx="18" fill="url(#halo)"/>')

    a(motto_paths(t))

    # name + tagline
    d, nw = text_path("Livio Antonielli", 72, 132, 78, "display", tracking=-1.2)
    a(f'<path d="{d}" fill="{t["name"]}"/>')
    for i, line in enumerate(["Open-source workflows for bacterial and fungal",
                              "genomics, microbiome profiling and machine learning"]):
        d, _ = text_path(line, 72, 220 + i * 31, 23, "regular")
        a(f'<path d="{d}" fill="{t["tag"]}"/>')
    # chip
    cy = 291
    d, cw = text_path("github.com/iLivius", 72 + 14, cy + 0, 14, "mono")
    a(f'<rect x="72" y="{cy-19}" width="{cw+28}" height="28" rx="6" fill="{t["chip_bg"]}" stroke="{t["chip_stroke"]}"/>')
    a(f'<path d="{d}" fill="{t["chip_text"]}"/>')
    # move tagline up: chip below tagline would collide; handled via coordinates above

    # metro lines: bundle starts under the name, fans out to four stations
    x0, xb, xs = 74, 600, 1000      # start, branch point, station
    ys0 = [156, 163, 170, 177]       # bundle under name
    ys1 = [64, 128, 192, 256]        # station rows
    paths = []
    for i in range(4):
        y0, y1 = ys0[i], ys1[i]
        xc = xb + 70 + i * 26        # stagger the bends slightly
        xe = xc + 170
        p = (f"M{x0} {y0} H{xc} C{xc+85} {y0} {xe-85} {y1} {xe} {y1} H{xs}")
        paths.append(p)
    # glow underlay
    if t["line_glow"]:
        for p, c in zip(paths, t["lines"]):
            a(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="7" stroke-opacity="0.35" filter="url(#soft)"/>')
    for p, c in zip(paths, t["lines"]):
        a(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="3.2" stroke-linecap="round"/>')
    # travelling pulses
    for i, (p, c) in enumerate(zip(paths, t["lines"])):
        a(f'<path class="pulse p{i}" d="{p}" fill="none" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round"{' filter="url(#glow)"' if theme=="dark" else ' stroke-opacity="0.9"'}/>')
    # origin dots
    for y, c in zip(ys0, t["lines"]):
        a(f'<circle cx="{x0}" cy="{y}" r="3.6" fill="{t["station_fill"]}" stroke="{c}" stroke-width="2"/>')
    # stations + labels
    for (name, sub), y, c in zip(WORKFLOWS, ys1, t["lines"]):
        if t["line_glow"]:
            a(f'<circle cx="{xs}" cy="{y}" r="11" fill="{c}" fill-opacity="0.35" filter="url(#soft)"/>')
        a(f'<circle cx="{xs}" cy="{y}" r="7.5" fill="{t["station_fill"]}" stroke="{c}" stroke-width="3"/>')
        d, _ = text_path(name, xs + 24, y + 1, 26, "semibold")
        a(f'<path d="{d}" fill="{c}"/>')
        d, _ = text_path(sub, xs + 24, y + 24, 17, "regular")
        a(f'<path d="{d}" fill="{t["muted"]}"/>')
    a('</svg>')
    return "\n".join(out)

if __name__ == "__main__":
    outdir = sys.argv[1]
    for th in THEMES:
        with open(f"{outdir}/header-{th}.svg", "w") as fh:
            fh.write(build(th))
    print("ok")
