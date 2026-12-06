# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The checkers board as it is: every dark square numbered, glossy white
and black pieces, kings with a gold crown, Emkay's last move drawn as a
path (with a cross where it took), and how many pieces each has. One plain
SVG - 800 x 500 lying, 480 x 960 standing - no scripts, no filters."""
from xml.sax.saxutils import escape

from .engine import rc

BG = "#12161c"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"
LIGHT, DARK = "#efe3c8", "#7a5232"


def _defs():
    return ('<defs><radialGradient id="pw" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#ffffff"/>'
            '<stop offset="0.6" stop-color="#ebe5d6"/><stop offset="1" stop-color="#c8bea8"/></radialGradient>'
            '<radialGradient id="pb" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#8a5a5a"/>'
            '<stop offset="0.45" stop-color="#4a1e1e"/><stop offset="1" stop-color="#1a0808"/></radialGradient></defs>')


def _crown(x, y, s):
    pts = [(-1, 0.55), (-1, -0.35), (-0.5, 0.1), (0, -0.6), (0.5, 0.1), (1, -0.35), (1, 0.55)]
    d = " ".join(f"{x + px * s:.1f},{y + py * s:.1f}" for px, py in pts)
    return f'<polygon points="{d}" fill="{GOLD}" stroke="#8a6a10" stroke-width="1"/>'


def _piece(x, y, r, piece):
    side = piece.lower()
    rim = "#9a9080" if side == "w" else "#c9a24a"
    out = (f'<circle cx="{x:.1f}" cy="{y + r * 0.16:.1f}" r="{r:.1f}" fill="#000" fill-opacity="0.4"/>'
           f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#p{side})" stroke="{rim}" stroke-width="{r * 0.08:.1f}"/>'
           f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.66:.1f}" fill="none" stroke="{rim}" stroke-opacity="0.6" stroke-width="{r * 0.06:.1f}"/>')
    if piece.isupper():
        out += _crown(x, y, r * 0.48)
    return out


def board(g, x0, y0, size):
    cell = size / 8
    centre = lambda n: (x0 + (rc(n)[1] + 0.5) * cell, y0 + (rc(n)[0] + 0.5) * cell)
    out = [f'<rect x="{x0 - 6}" y="{y0 - 6}" width="{size + 12}" height="{size + 12}" rx="8" fill="#3b2412"/>']
    for r in range(8):
        for c in range(8):
            fill = DARK if (r + c) % 2 else LIGHT
            out.append(f'<rect x="{x0 + c * cell:.1f}" y="{y0 + r * cell:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{fill}"/>')
    for n in range(1, 33):
        x, y = centre(n)
        out.append(f'<text x="{x - cell * 0.42:.1f}" y="{y - cell * 0.28:.1f}" font-size="{cell * 0.2:.0f}" '
                   f'font-weight="bold" fill="#f3e2c7" fill-opacity="0.85" {FONT}>{n}</text>')
    last = g.get("last")
    if last:
        pts = " ".join(f"{centre(n)[0]:.1f},{centre(n)[1]:.1f}" for n in last["path"])
        out.append(f'<polyline points="{pts}" fill="none" stroke="{GOLD}" stroke-width="{cell * 0.08:.1f}" '
                   f'stroke-dasharray="{cell * 0.14:.1f} {cell * 0.1:.1f}" stroke-linecap="round"/>')
        x, y = centre(last["path"][0])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.14:.1f}" fill="{GOLD}"/>')
    for key, piece in g["board"].items():
        x, y = centre(int(key))
        out.append(_piece(x, y, cell * 0.36, piece))
    if last:
        x, y = centre(last["path"][-1])
        out.append(f'<rect x="{x - cell / 2 + 2:.1f}" y="{y - cell / 2 + 2:.1f}" width="{cell - 4:.1f}" height="{cell - 4:.1f}" '
                   f'fill="none" stroke="{GOLD}" stroke-width="3.5" rx="4"/>')
        for t in last["taken"]:
            x, y = centre(t)
            d = cell * 0.2
            out.append(f'<path d="M{x - d:.1f} {y - d:.1f} L{x + d:.1f} {y + d:.1f} M{x + d:.1f} {y - d:.1f} L{x - d:.1f} {y + d:.1f}" '
                       f'stroke="#ff5a4e" stroke-width="{cell * 0.08:.1f}" stroke-linecap="round"/>')
    return "".join(out)


def _player(g, words, side, x, y, w, name):
    n = sum(1 for p in g["board"].values() if p.lower() == side)
    kings = sum(1 for p in g["board"].values() if p == side.upper())
    out = [_piece(x + 18, y, 16, side),
           f'<text x="{x + 46}" y="{y + 8}" font-size="24" font-weight="bold" fill="#e9edf5" {FONT}>{escape(name)}</text>',
           f'<text x="{x + w}" y="{y + 9}" text-anchor="end" font-size="30" font-weight="bold" fill="#e9edf5" {FONT}>{n}</text>']
    for k in range(kings):
        out.append(_piece(x + 18 + k * 30, y + 42, 11, side.upper()))
    return "".join(out)


def _banner(g, words, x, y, w):
    from .engine import moves
    p = words.get("panel", {})
    if g.get("over"):
        text, colour = p.get(g["over"], ""), GOLD if g["over"] == "won" else "#e9edf5"
    else:
        opts = moves(g["board"], "w", g["rules"])
        text, colour = (p.get("must_capture", ""), "#ff8a7a") if opts and opts[0][1] else (p.get("your_turn", ""), "#a9b7d0")
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-size="26" font-weight="bold" fill="{colour}" '
            f'{FONT}>{escape(text)}</text>')


def compose(g, words, title="CHECKERS", portrait=False):
    p = words.get("panel", {})
    head = (f'<text x="{{x}}" y="{{y}}" text-anchor="{{a}}" font-size="34" font-weight="bold" letter-spacing="4" '
            f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
    if portrait:
        W, H = 480, 960
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', _defs(),
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=W / 2, y=58, a="middle"),
                 _player(g, words, "b", 30, 120, W - 60, p.get("emkay", "Emkay")),
                 board(g, 26, 210, W - 52),
                 _player(g, words, "w", 30, 730, W - 60, p.get("you", "You")),
                 _banner(g, words, 0, 900, W), "</svg>"]
    else:
        W, H = 800, 500
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', _defs(),
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', board(g, 22, 22, 456),
                 head.format(x=510, y=64, a="start"),
                 _player(g, words, "b", 510, 140, 268, p.get("emkay", "Emkay")),
                 _player(g, words, "w", 510, 290, 268, p.get("you", "You")),
                 _banner(g, words, 510, 452, 268), "</svg>"]
    return "".join(parts)
