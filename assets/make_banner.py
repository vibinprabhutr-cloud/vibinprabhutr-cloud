"""Writes banner-dark.svg and banner-light.svg next to this file. Run: python assets/make_banner.py"""
import base64
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).parent
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
PALETTES = {
    "dark": dict(bg="#161b22", border="#30363d", text="#e6edf3", muted="#8b949e", accent="#2dd4bf"),
    "light": dict(bg="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e", accent="#0f766e"),
}


def helix(x0=1000, x1=1240, cy=160, amp=78, period=120):
    y = lambda x, s: cy + s * amp * math.sin(2 * math.pi * (x - x0) / period)
    strand = lambda s: "M" + " L".join(f"{x},{y(x, s):.1f}" for x in range(x0, x1 + 1, 4))
    rungs = []
    for i, x in enumerate(range(x0 + 6, x1, 12)):
        if abs(y(x, 1) - cy) > 8:  # skip rungs where the strands cross
            rungs.append(f'<line class="rung" x1="{x}" y1="{y(x, 1):.1f}" x2="{x}" y2="{y(x, -1):.1f}" '
                         f'style="animation-delay:-{i * 0.2:.1f}s"/>')
    return strand(1), strand(-1), "\n    ".join(rungs)


def dots():
    rnd = random.Random(7)  # fixed seed so the banner doesn't change between runs
    return "\n    ".join(
        f'<circle class="dot" cx="{rnd.randint(900, 1265)}" cy="{rnd.randint(18, 302)}" r="{rnd.choice([2, 2.5, 3, 4, 5])}" '
        f'style="animation-delay:-{rnd.uniform(0, 5):.1f}s"/>'
        for _ in range(22))


def render(p: dict) -> str:
    photo = base64.b64encode((HERE / "avatar.jpg").read_bytes()).decode()
    s1, s2, rungs = helix()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320" role="img" aria-label="Vibin Prabhu TR: Microbiome ML, Biomedical NLP, Clinical data">
  <style>
    .rung {{ stroke: {p['accent']}; stroke-width: 2.5; stroke-linecap: round; animation: pulse 3.2s ease-in-out infinite; }}
    .dot {{ fill: {p['accent']}; opacity: .18; animation: twinkle 5s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: .2; }} 50% {{ opacity: .95; }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: .1; }} 50% {{ opacity: .35; }} }}
    @media (prefers-reduced-motion: reduce) {{ .rung, .dot {{ animation: none; }} }}
  </style>
  <defs>
    <radialGradient id="glow" cx="85%" cy="20%" r="60%">
      <stop offset="0" stop-color="{p['accent']}" stop-opacity=".16"/>
      <stop offset="1" stop-color="{p['accent']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="face"><circle cx="170" cy="160" r="110"/></clipPath>
  </defs>
  <rect x="1" y="1" width="1278" height="318" rx="16" fill="{p['bg']}" stroke="{p['border']}" stroke-width="2"/>
  <rect x="1" y="1" width="1278" height="318" rx="16" fill="url(#glow)"/>
  <g>
    {dots()}
  </g>
  <path d="{s2}" fill="none" stroke="{p['accent']}" stroke-width="3" stroke-opacity=".45"/>
  <g>
    {rungs}
  </g>
  <path d="{s1}" fill="none" stroke="{p['accent']}" stroke-width="3.5"/>
  <image href="data:image/jpeg;base64,{photo}" x="60" y="50" width="220" height="220" clip-path="url(#face)"/>
  <circle cx="170" cy="160" r="113" fill="none" stroke="{p['accent']}" stroke-width="4"/>
  <g font-family="{FONT}">
    <text x="320" y="148" font-size="58" font-weight="700" fill="{p['text']}">Vibin Prabhu TR</text>
    <text x="322" y="196" font-size="24" font-weight="600" fill="{p['accent']}">Microbiome ML · Biomedical NLP · Clinical data</text>
    <text x="322" y="236" font-size="19" fill="{p['muted']}">IIT Kharagpur · Biotechnology &amp; Biochemical Engineering</text>
  </g>
</svg>
"""


if __name__ == "__main__":
    for name, palette in PALETTES.items():
        out = HERE / f"banner-{name}.svg"
        out.write_text(render(palette), encoding="utf-8")
        ET.parse(out)  # self-check: valid XML
        size = out.stat().st_size
        assert size < 80_000, f"{out.name} is {size} bytes"
        print(f"{out.name}: {size} bytes")
