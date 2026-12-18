"""Writes banner-dark.svg and banner-light.svg next to this file. Run: python assets/make_banner.py"""
import math
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).parent
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
PALETTES = {
    "dark": dict(bg="#161b22", border="#30363d", text="#e6edf3", muted="#8b949e", a="#2dd4bf", b="#a78bfa"),
    "light": dict(bg="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e", a="#0f766e", b="#7c3aed"),
}
W, P, A, RIB = 540, 130, 58, 10  # visible length, pitch (one turn), radius, ribbon width
GROOVE = 0.75 * math.pi  # second strand trails by 135°, giving a narrow (minor) and a wide (major) groove


def helix(p):
    """B-DNA drawn W+P long, so sliding it left by one pitch P loops seamlessly (looks like spinning).
    Backbones are ribbons on the helix surface: thin where they turn away, wide where they cross."""
    def theta(t, strand):
        return 2 * math.pi * t / P + strand * GROOVE

    back, front = [], []
    for strand, color in ((0, p["a"]), (1, p["b"])):
        runs, run, near = [], [], None
        for t in range(0, W + P + 1, 2):
            facing = math.cos(theta(t, strand)) >= 0  # outer face toward the viewer
            if near is not None and facing != near:
                runs.append((near, run))
                run = run[-1:]
            run.append((t, A * math.sin(theta(t, strand))))
            near = facing
        runs.append((near, run))
        for is_front, run in runs:
            edge = (" L".join(f"{t - RIB / 2:g},{y:.1f}" for t, y in run) + " L"
                    + " L".join(f"{t + RIB / 2:g},{y:.1f}" for t, y in reversed(run)))
            band = (f'<path d="M{edge} Z" fill="{color}" fill-opacity="{.95 if is_front else .28}" stroke="{color}" '
                    f'stroke-opacity="{1 if is_front else .35}" stroke-width=".8" stroke-linejoin="round"/>')
            if is_front:  # glossy highlight along the lit face, as in the reference sketch
                band += f'<path d="M{" L".join(f"{t},{y:.1f}" for t, y in run)}" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.2"/>'
            (front if is_front else back).append(band)

    rods = []  # 10 base pairs per turn
    for i, t in enumerate(range(P // 20, W + P, P // 10)):
        y0, y1 = A * math.sin(theta(t, 0)), A * math.sin(theta(t, 1))
        depth = (math.cos(theta(t, 0)) + math.cos(theta(t, 1))) / 2
        c0, c1 = (p["a"], p["b"]) if i % 2 else (p["b"], p["a"])
        mid = (y0 + y1) / 2
        rods.append(f'<g stroke-opacity="{.3 + .5 * (depth + 1) / 2:.2f}"><line x1="{t}" y1="{y0:.1f}" x2="{t}" y2="{mid:.1f}" stroke="{c0}"/>'
                    f'<line x1="{t}" y1="{mid:.1f}" x2="{t}" y2="{y1:.1f}" stroke="{c1}"/></g>')

    return "\n      ".join(back + [f'<g stroke-width="4" stroke-linecap="round">{"".join(rods)}</g>'] + front)


def end_labels(p):
    """5′/3′ at each end: the strands run in opposite directions."""
    x0, x1, top, bottom = W * .1, W * .9, -A - 10, A + 20
    return "".join(f'<text x="{x:g}" y="{y}" text-anchor="middle">{label}</text>'
                   for x, y, label in ((x0, top, "5′"), (x0, bottom, "3′"), (x1, top, "3′"), (x1, bottom, "5′")))


SHAPES = {
    "rod": lambda c: (f'<rect x="-17" y="-6.5" width="34" height="13" rx="6.5" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-opacity=".55" stroke-width="1.5"/>'
                      f'<path d="M17,0 q6,-6 12,0 t12,0 t12,0" fill="none" stroke="{c}" stroke-opacity=".4" stroke-width="1.5"/>'),
    "cocci": lambda c: "".join(f'<circle cx="{x}" r="6" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-opacity=".55" stroke-width="1.5"/>' for x in (-18, -6, 6, 18)),
    "diplo": lambda c: "".join(f'<circle cx="{x}" r="7" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-opacity=".55" stroke-width="1.5"/>' for x in (-6.5, 6.5)),
    "spiral": lambda c: f'<path d="M-24,0 q6,-10 12,0 t12,0 t12,0 t12,0" fill="none" stroke="{c}" stroke-opacity=".5" stroke-width="3.5" stroke-linecap="round"/>',
}
# (x, y, shape, angle, colour key): hand-placed in the corners the diagonal helix leaves free
MICROBES = [(700, 45, "rod", 25, "b"), (815, 32, "diplo", -30, "a"), (930, 38, "spiral", 10, "a"),
            (1050, 26, "cocci", -15, "b"), (860, 296, "spiral", -10, "b"), (990, 290, "rod", 15, "a"),
            (1110, 272, "cocci", 30, "a"), (1215, 228, "diplo", 40, "b"), (1250, 296, "rod", -40, "b")]


def microbes(p):
    return "\n    ".join(
        f'<g class="float" style="animation-delay:-{i * 0.7:.1f}s"><g transform="translate({x} {y}) rotate({ang})">{SHAPES[kind](p[c])}</g></g>'
        for i, (x, y, kind, ang, c) in enumerate(MICROBES))


def render(p: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320" role="img" aria-label="Vibin Prabhu T R: Microbiome ML, Biomedical NLP, Clinical data">
  <style>
    .spin {{ animation: spin 12s linear infinite; }}
    .float {{ animation: float 7s ease-in-out infinite; }}
    @keyframes spin {{ to {{ transform: translateX(-{P}px); }} }}
    @keyframes float {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-6px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .spin, .float {{ animation: none; }} }}
  </style>
  <defs>
    <clipPath id="card"><rect x="1" y="1" width="1278" height="318" rx="16"/></clipPath>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="28"/></filter>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['a']}"/><stop offset="1" stop-color="{p['b']}"/></linearGradient>
    <linearGradient id="fadeGrad"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <mask id="fade" maskUnits="userSpaceOnUse" x="0" y="-90" width="{W}" height="180"><rect x="0" y="-90" width="{W}" height="180" fill="url(#fadeGrad)"/></mask>
  </defs>
  <rect x="1" y="1" width="1278" height="318" rx="16" fill="{p['bg']}"/>
  <g clip-path="url(#card)" filter="url(#blur)">
    <circle cx="90" cy="40" r="100" fill="{p['a']}" fill-opacity=".12"/>
    <circle cx="1180" cy="60" r="90" fill="{p['b']}" fill-opacity=".2"/>
    <circle cx="960" cy="270" r="80" fill="{p['a']}" fill-opacity=".16"/>
  </g>
  <g clip-path="url(#card)">
    {microbes(p)}
  </g>
  <g transform="translate(960 164) rotate(-18) translate({-W // 2} 0)">
    <g mask="url(#fade)">
      <g class="spin">
      {helix(p)}
      </g>
    </g>
    <g font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="14" fill="{p['muted']}">{end_labels(p)}</g>
  </g>
  <rect x="1" y="1" width="1278" height="318" rx="16" fill="none" stroke="{p['border']}" stroke-width="2"/>
  <rect x="66" y="78" width="56" height="4" rx="2" fill="url(#accent)"/>
  <g font-family="{FONT}">
    <text x="64" y="146" font-size="62" font-weight="700" fill="{p['text']}">Vibin Prabhu T R</text>
    <text x="66" y="194" font-size="24" font-weight="600" fill="{p['a']}">Microbiome ML · Biomedical NLP · Clinical data</text>
    <text x="66" y="234" font-size="19" fill="{p['muted']}">IIT Kharagpur · Biotechnology &amp; Biochemical Engineering</text>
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
