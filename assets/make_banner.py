"""Writes banner-dark.svg and banner-light.svg next to this file. Run: python assets/make_banner.py"""
import base64
import math
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).parent
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
PALETTES = {
    "dark": dict(bg="#161b22", border="#30363d", text="#e6edf3", muted="#8b949e", a="#2dd4bf", b="#a78bfa"),
    "light": dict(bg="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e", a="#0f766e", b="#7c3aed"),
}
W, P, A = 380, 120, 58  # helix visible length, period (one full turn), amplitude


def helix(p):
    """3D-looking double helix drawn W+P long, so sliding it left by P loops seamlessly (looks like spinning)."""
    def at(x, strand):  # -> (y, depth); depth +1 = nearest the viewer
        t = 2 * math.pi * x / P + strand * math.pi
        return A * math.sin(t), math.cos(t)

    back, front = [], []
    for strand, color in ((0, p["a"]), (1, p["b"])):
        run, near = [], None
        for x in range(0, W + P + 1, 3):
            y, z = at(x, strand)
            if near is not None and (z >= 0) != near:
                (front if near else back).append(run)
                run = run[-1:]
            run.append((x, y, color))
            near = z >= 0
        (front if near else back).append(run)

    def strand_path(run, is_front):
        d = "M" + " L".join(f"{x},{y:.1f}" for x, y, _ in run)
        return (f'<path d="{d}" fill="none" stroke="{run[0][2]}" stroke-linecap="round" '
                f'stroke-width="{4.5 if is_front else 3}" stroke-opacity="{1 if is_front else .4}"/>')

    rungs, beads_back, beads_front = [], [], []
    for i, x in enumerate(range(6, W + P, 12)):
        y0, z0 = at(x, 0)
        if abs(y0) < 7:  # strands cross here, no room for a base pair
            continue
        c0, c1 = (p["a"], p["b"]) if i % 2 else (p["b"], p["a"])  # alternate pair types
        rungs.append(f'<line x1="{x}" y1="{y0:.1f}" x2="{x}" y2="0" stroke="{c0}"/>'
                     f'<line x1="{x}" y1="0" x2="{x}" y2="{-y0:.1f}" stroke="{c1}"/>')
        for y, z, color in ((y0, z0, p["a"]), (-y0, -z0, p["b"])):
            bead = f'<circle cx="{x}" cy="{y:.1f}" r="{2.4 + 1.6 * (z + 1) / 2:.1f}" fill="{color}" fill-opacity="{.45 + .55 * (z + 1) / 2:.2f}"/>'
            (beads_front if z >= 0 else beads_back).append(bead)

    return "\n      ".join(
        [strand_path(r, False) for r in back] + beads_back
        + [f'<g stroke-width="2.5" stroke-opacity=".6">{"".join(rungs)}</g>']
        + [strand_path(r, True) for r in front] + beads_front)


SHAPES = {
    "rod": lambda c: (f'<rect x="-17" y="-6.5" width="34" height="13" rx="6.5" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-opacity=".55" stroke-width="1.5"/>'
                      f'<path d="M17,0 q6,-6 12,0 t12,0 t12,0" fill="none" stroke="{c}" stroke-opacity=".4" stroke-width="1.5"/>'),
    "cocci": lambda c: "".join(f'<circle cx="{x}" r="6" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-opacity=".55" stroke-width="1.5"/>' for x in (-18, -6, 6, 18)),
    "diplo": lambda c: "".join(f'<circle cx="{x}" r="7" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-opacity=".55" stroke-width="1.5"/>' for x in (-6.5, 6.5)),
    "spiral": lambda c: f'<path d="M-24,0 q6,-10 12,0 t12,0 t12,0 t12,0" fill="none" stroke="{c}" stroke-opacity=".5" stroke-width="3.5" stroke-linecap="round"/>',
}
# (x, y, shape, angle, colour key): hand-placed in the corners the diagonal helix leaves free
MICROBES = [(915, 52, "rod", 25, "b"), (1040, 34, "diplo", -30, "a"), (1150, 28, "spiral", 10, "a"),
            (1238, 52, "cocci", -15, "b"), (905, 268, "diplo", 40, "a"), (985, 296, "spiral", -10, "b"),
            (1105, 286, "rod", 15, "a"), (1215, 250, "cocci", 30, "a"), (1252, 292, "rod", -40, "b")]


def microbes(p):
    return "\n    ".join(
        f'<g class="float" style="animation-delay:-{i * 0.7:.1f}s"><g transform="translate({x} {y}) rotate({ang})">{SHAPES[kind](p[c])}</g></g>'
        for i, (x, y, kind, ang, c) in enumerate(MICROBES))


def render(p: dict) -> str:
    photo = base64.b64encode((HERE / "avatar.jpg").read_bytes()).decode()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320" role="img" aria-label="Vibin Prabhu T R: Microbiome ML, Biomedical NLP, Clinical data">
  <style>
    .spin {{ animation: spin 9s linear infinite; }}
    .float {{ animation: float 7s ease-in-out infinite; }}
    @keyframes spin {{ to {{ transform: translateX(-{P}px); }} }}
    @keyframes float {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-6px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .spin, .float {{ animation: none; }} }}
  </style>
  <defs>
    <clipPath id="card"><rect x="1" y="1" width="1278" height="318" rx="16"/></clipPath>
    <clipPath id="face"><circle cx="170" cy="160" r="110"/></clipPath>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="28"/></filter>
    <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['a']}"/><stop offset="1" stop-color="{p['b']}"/></linearGradient>
    <linearGradient id="fadeGrad"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <mask id="fade" maskUnits="userSpaceOnUse" x="0" y="-90" width="{W}" height="180"><rect x="0" y="-90" width="{W}" height="180" fill="url(#fadeGrad)"/></mask>
  </defs>
  <rect x="1" y="1" width="1278" height="318" rx="16" fill="{p['bg']}"/>
  <g clip-path="url(#card)" filter="url(#blur)">
    <circle cx="170" cy="160" r="120" fill="{p['a']}" fill-opacity=".16"/>
    <circle cx="1180" cy="60" r="90" fill="{p['b']}" fill-opacity=".2"/>
    <circle cx="960" cy="270" r="80" fill="{p['a']}" fill-opacity=".16"/>
  </g>
  <g clip-path="url(#card)">
    {microbes(p)}
  </g>
  <g transform="translate(1058 164) rotate(-18) translate({-W // 2} 0)">
    <g mask="url(#fade)">
      <g class="spin">
      {helix(p)}
      </g>
    </g>
  </g>
  <rect x="1" y="1" width="1278" height="318" rx="16" fill="none" stroke="{p['border']}" stroke-width="2"/>
  <image href="data:image/jpeg;base64,{photo}" x="60" y="50" width="220" height="220" clip-path="url(#face)"/>
  <circle cx="170" cy="160" r="113" fill="none" stroke="url(#ring)" stroke-width="4"/>
  <g font-family="{FONT}">
    <text x="320" y="148" font-size="58" font-weight="700" fill="{p['text']}">Vibin Prabhu T R</text>
    <text x="322" y="196" font-size="24" font-weight="600" fill="{p['a']}">Microbiome ML · Biomedical NLP · Clinical data</text>
    <text x="322" y="236" font-size="19" fill="{p['muted']}">IIT Kharagpur · Biotechnology &amp; Biochemical Engineering</text>
  </g>
</svg>
"""


if __name__ == "__main__":
    for name, palette in PALETTES.items():
        out = HERE / f"banner-{name}.svg"
        out.write_text(render(palette), encoding="utf-8")
        ET.parse(out)  # self-check: valid XML (our own output, not untrusted input)
        size = out.stat().st_size
        assert size < 80_000, f"{out.name} is {size} bytes"
        print(f"{out.name}: {size} bytes")
