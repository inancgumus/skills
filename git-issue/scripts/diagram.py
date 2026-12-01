#!/usr/bin/env python3
"""Hand-placed issue diagrams in the house style (grafana/error-tracking#525, #574): white canvas, rounded boxes,
status colors, red "gap" pills under the box they belong to, a legend, and a few bullet notes at the bottom.

Use it from a small script next to the issue's other pictures:

    import sys; sys.path.insert(0, "/Users/inanc/.claude/skills/git-issue/scripts")
    from diagram import Diagram
    d = Diagram(1400, 720, "gcx for Error Tracking", "One line that says what the picture shows")
    d.box(40, 170, 220, 80, "Person", ["triage, deploy gate"])               # actor (grey)
    d.box(340, 150, 300, 90, "gcx error-tracking", ["alias gcx et"], "review")
    d.pill(490, 252, "Viewers can still write (#505)")                        # a gap, under its box
    d.arrow([(260, 205), (340, 195)], curve=True)
    d.arrow([(640, 195), (900, 195)], dashed=True); d.tag(770, 195, "not built yet")
    d.legend(900, 130); d.notes(40, 655, ["--project takes an ID or name"])
    d.save("/path/issues/gcx.svg")                                            # writes .svg and a 2x .png

Kinds: actor (grey: people, CI, agents), live (green), review (blue), gap (red), todo (dashed white: not done yet).
Coordinates are in a 1400-wide canvas; keep 40 px margins, ~80 px gaps between columns, and pills 12 px under their box.
"""
import html, pathlib, subprocess, tempfile

KINDS = {  # fill, stroke, text
    "live": ("#dcfce7", "#22c55e", "#15803d"),
    "review": ("#dbeafe", "#3b82f6", "#1d4ed8"),
    "gap": ("#fee2e2", "#ef4444", "#b91c1c"),
    "actor": ("#f1f5f9", "#94a3b8", "#4b5563"),
    "todo": ("#ffffff", "#94a3b8", "#4b5563"),
}
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
e = html.escape


class Diagram:
    def __init__(self, w, h, title, subtitle):
        self.w, self.h, self.o = w, h, [f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
                                        f'<text x="40" y="60" class="title">{e(title)}</text>',
                                        f'<text x="40" y="92" class="subtitle">{e(subtitle)}</text>']

    def box(self, x, y, w, h, title, subs=(), kind="actor", mono=()):
        fill, stroke, _ = KINDS[kind]
        dash = ' stroke-dasharray="7 5"' if kind == "todo" else ""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>')
        n = len(subs) + len(mono)
        ty = y + h / 2 - (22 + 21 * n) / 2 + 18
        self.o.append(f'<text x="{x + w / 2}" y="{ty}" class="label">{e(title)}</text>')
        for i, s in enumerate(subs):
            self.o.append(f'<text x="{x + w / 2}" y="{ty + 24 + 21 * i}" class="sub">{e(s)}</text>')
        for i, s in enumerate(mono):  # command lists, like "projects · errors · events"
            self.o.append(f'<text x="{x + w / 2}" y="{ty + 30 + 21 * (len(subs) + i)}" class="mono">{e(s)}</text>')

    def pill(self, cx, y, text, kind="gap"):
        fill, stroke, tc = KINDS[kind]
        w = len(text) * 7.4 + 30
        self.o.append(f'<rect x="{cx - w / 2}" y="{y}" width="{w}" height="28" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
        self.o.append(f'<text x="{cx}" y="{y + 19}" class="pill" fill="{tc}">{e(text)}</text>')

    def tag(self, cx, cy, text):  # a label sitting on an arrow
        w = len(text) * 7.2 + 24
        self.o.append(f'<rect x="{cx - w / 2}" y="{cy - 13}" width="{w}" height="24" rx="5" fill="#ffffff" stroke="#cbd5e1"/>')
        self.o.append(f'<text x="{cx}" y="{cy + 4}" class="tag">{e(text)}</text>')

    def arrow(self, pts, dashed=False, curve=False):
        if curve and len(pts) == 2:
            (x1, y1), (x2, y2) = pts
            m = (x1 + x2) / 2
            d = f"M{x1},{y1} C{m},{y1} {m},{y2} {x2},{y2}"
        else:
            d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        dash = ' stroke-dasharray="8 6"' if dashed else ""
        self.o.append(f'<path d="{d}" class="arrow"{dash} marker-end="url(#head)"/>')

    def legend(self, x, y, items=(("live", "live"), ("review", "in review"), ("gap", "gap")), dashed="not done yet"):
        for kind, text in items:
            fill, stroke, _ = KINDS[kind]
            self.o.append(f'<rect x="{x}" y="{y - 14}" width="22" height="18" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
            self.o.append(f'<text x="{x + 32}" y="{y}" class="note">{e(text)}</text>')
            x += 52 + len(text) * 8
        if dashed:
            self.o.append(f'<path d="M{x},{y - 5} L{x + 30},{y - 5}" stroke="#4b5563" stroke-width="2" stroke-dasharray="6 5"/>')
            self.o.append(f'<text x="{x + 42}" y="{y}" class="note">{e(dashed)}</text>')

    def notes(self, x, y, lines):
        for i, t in enumerate(lines):
            self.o.append(f'<text x="{x}" y="{y + 22 * i}" class="note">• {e(t)}</text>')

    def svg(self):
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" font-family="-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif">
<style>
.title {{ font-size: 30px; font-weight: 700; fill: #1d2433; }}
.subtitle {{ font-size: 17px; fill: #5b6475; }}
.label {{ font-size: 19px; font-weight: 700; fill: #1d2433; text-anchor: middle; }}
.sub {{ font-size: 15px; fill: #4b5563; text-anchor: middle; }}
.mono {{ font-size: 15px; fill: #1d2433; text-anchor: middle; font-family: Menlo, 'SF Mono', monospace; }}
.pill {{ font-size: 13.5px; text-anchor: middle; }}
.tag {{ font-size: 13.5px; fill: #4b5563; text-anchor: middle; }}
.arrow {{ fill: none; stroke: #4b5563; stroke-width: 2; }}
.note {{ font-size: 15px; fill: #4b5563; }}
</style>
<defs><marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#4b5563"/></marker></defs>
{chr(10).join(self.o)}
</svg>
'''

    def save(self, path):
        """Write the SVG and render a 2x PNG with headless Chrome (fresh throwaway profile, no sign-ins)."""
        svg = pathlib.Path(path).resolve().with_suffix(".svg")
        png = svg.with_suffix(".png")
        svg.write_text(self.svg())
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--hide-scrollbars",
                            "--force-device-scale-factor=2", f"--window-size={self.w},{self.h}", f"--screenshot={png}", svg.as_uri()],
                           check=True, capture_output=True)
        return png
