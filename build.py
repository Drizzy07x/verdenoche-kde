#!/usr/bin/env python3
"""Generates the assets for VerdeNoche (dark) and VerdeDía (light).

For each variant it produces: color scheme (KDE + Plasma theme), Plasma
panel/dialog/task SVGs, Aurorae window decoration and wallpaper. It also
generates the logo, the SDDM/splash background and the cursor theme.

Edit the palettes in THEMES and run:  python3 build.py && ./install.sh
Requires `ksvgtopng` (KDE) and `magick` (ImageMagick) for the PNG output.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

GREEN = "#73ba25"
TEAL = "#35b9ab"
RED = "#e84855"
BG_DEEP = "#0e100f"

THEMES = [
    {
        "name": "VerdeNoche",
        "label": "VerdeNoche",
        "dark": True,
        # Aurorae
        "title_active": "#161917",
        "title_inactive": "#222623",
        "border_active": "#2f4a22",
        "accent_top": GREEN,
        "close_fg": "#ff6b76",
        "border_inactive": "#2a2f2b",
        "fg": "#e8ece9",
        "fg_inactive": "#8a958e",
        "fg_deactivated": "#4a524c",
        "shadow": 0.38,
        "hover_fg": "#0e100f",
        # Wallpaper
        "wp_glow": "#1f3a17", "wp_mid": "#121815", "wp_base": BG_DEEP,
        "wp_corner": TEAL, "wp_corner_op": 0.16, "wp_line": GREEN, "wp_line_op": 0.55, "wp_hex_op": 0.16,
        # Color scheme (R,G,B)
        "colors": {
            "fg": "232,236,233", "fgi": "150,160,153", "active": "115,186,37",
            "link": "53,185,171", "visited": "160,130,220",
            "neg": "232,72,85", "neu": "240,160,40", "pos": "115,186,37",
            "focus": "115,186,37", "hover": "53,185,171",
            "button": ("40,45,42", "33,77,58"),
            "complementary": ("16,18,17", "33,77,58"),
            "header": ("22,25,23", "26,29,27"),
            "header_inactive": ("26,29,27", "22,25,23"),
            "tooltip": ("22,25,23", "26,29,27"),
            "view": ("18,20,19", "24,27,25"),
            "window": ("26,29,27", "34,38,35"),
            "wm": ("22,25,23", "232,236,233", "26,29,27", "150,160,153"),
        },
    },
    {
        "name": "VerdeDia",
        "label": "VerdeDía",
        "dark": False,
        "title_active": "#dbe7d2",
        "title_inactive": "#f1f4f1",
        "border_active": "#8fc45a",
        "accent_top": "#5a9e1c",
        "close_fg": "#c62f3c",
        "border_inactive": "#c5cdc5",
        "fg": "#1c211e",
        "fg_inactive": "#68736c",
        "fg_deactivated": "#b5bdb7",
        "shadow": 0.22,
        "hover_fg": "#0e100f",
        "wp_glow": "#cfe8b5", "wp_mid": "#e9f1e6", "wp_base": "#f5f8f4",
        "wp_corner": TEAL, "wp_corner_op": 0.22, "wp_line": "#4e9a1a", "wp_line_op": 0.6, "wp_hex_op": 0.22,
        "colors": {
            "fg": "28,33,30", "fgi": "84,94,88", "active": "48,104,10",
            "link": "14,104,96", "visited": "110,70,170",
            "neg": "180,32,46", "neu": "146,82,0", "pos": "48,104,10",
            "focus": "115,186,37", "hover": "53,185,171",
            "button": ("236,240,236", "214,232,200"),
            # Complementary is used for dark surfaces (OSDs, etc.)
            "complementary": ("26,29,27", "33,77,58"),
            "header": ("227,233,227", "236,240,236"),
            "header_inactive": ("238,242,238", "227,233,227"),
            "tooltip": ("250,251,250", "242,245,242"),
            "view": ("252,253,252", "244,247,244"),
            "window": ("242,245,242", "232,237,232"),
            "wm": ("227,233,227", "28,33,30", "238,242,238", "100,112,104"),
        },
    },
]

# ---- Aurorae window decoration ---------------------------------------------
P = 14   # shadow padding
R = 8    # top corner radius


def write(path, text):
    path = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def frame(prefix, x0, y0, title, border, SH, top=None):
    """9-piece FrameSvg with shadow and rounded top corners.

    Columns: [shadow P | window ...]; corner pieces are C = P + R wide.
    """
    C = P + R
    B = P + 1
    gid = prefix
    top = top or border  # color of the top edge and top corners
    d = []
    defs = []
    X = [x0, x0 + C, x0 + 2 * C]
    Y = [y0, y0 + C, y0 + 2 * C]

    def radial(name, cx, cy, r, inner):
        defs.append(f'<radialGradient id="{gid}-{name}" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
                    f'<stop offset="{inner:.3f}" stop-color="#000" stop-opacity="{SH}"/>'
                    f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')

    def linear(name, x1, y1, x2, y2):
        defs.append(f'<linearGradient id="{gid}-{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" gradientUnits="userSpaceOnUse">'
                    f'<stop offset="0" stop-color="#000" stop-opacity="{SH}"/>'
                    f'<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>')

    def rect(x, y, w, h, fill):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'

    def g(name, body):
        d.append(f'<g id="{prefix}-{name}">{body}</g>')

    # top left
    x, y = X[0], Y[0]
    radial("tl", x + C, y + C, C, R / C)
    g("topleft", rect(x, y, C, C, f"url(#{gid}-tl)")
      + f'<path d="M{x+P},{y+C} V{y+P+R} A{R},{R} 0 0 1 {x+P+R},{y+P} H{x+C} V{y+C} Z" fill="{top}"/>'
      + f'<path d="M{x+P+1},{y+C} V{y+P+R} A{R-1},{R-1} 0 0 1 {x+P+R},{y+P+1} H{x+C} V{y+C} Z" fill="{title}"/>')
    # top
    x = X[1]
    linear("t", 0, y + P, 0, y)
    g("top", rect(x, y, C, P, f"url(#{gid}-t)") + rect(x, y + P, C, 1, top) + rect(x, y + P + 1, C, C - P - 1, title))
    # top right
    x = X[2]
    radial("tr", x, y + C, C, R / C)
    g("topright", rect(x, y, C, C, f"url(#{gid}-tr)")
      + f'<path d="M{x},{y+C} V{y+P} A{R},{R} 0 0 1 {x+R},{y+P+R} V{y+C} Z" fill="{top}"/>'
      + f'<path d="M{x},{y+C} V{y+P+1} A{R-1},{R-1} 0 0 1 {x+R-1},{y+P+R} V{y+C} Z" fill="{title}"/>')
    # left / center / right
    y = Y[1]
    linear("l", X[0] + P, 0, X[0], 0)
    g("left", rect(X[0], y, P, C, f"url(#{gid}-l)") + rect(X[0] + P, y, 1, C, border) + rect(X[0] + P + 1, y, C - P - 1, C, title))
    g("center", rect(X[1], y, C, C, title))
    linear("r", X[2] + R, 0, X[2] + C, 0)
    g("right", rect(X[2], y, R - 1, C, title) + rect(X[2] + R - 1, y, 1, C, border) + rect(X[2] + R, y, P, C, f"url(#{gid}-r)"))
    # bottom
    y = Y[2]
    radial("bl", X[0] + P, y, P, 0)
    g("bottomleft", rect(X[0], y, C, B, f"url(#{gid}-bl)") + rect(X[0] + P, y, C - P, 1, border))
    linear("b", 0, y + 1, 0, y + B)
    g("bottom", rect(X[1], y, C, 1, border) + rect(X[1], y + 1, C, P, f"url(#{gid}-b)"))
    radial("br", X[2] + R, y, P, 0)
    g("bottomright", rect(X[2], y, C, B, f"url(#{gid}-br)") + rect(X[2], y, R, 1, border))

    return "<defs>" + "".join(defs) + "</defs>\n" + "\n".join(d), 3 * C, 2 * C + B


def flat_frame(prefix, x0, y0, color):
    """Flat frame without shadow (maximized windows)."""
    s = 4
    names = ["topleft", "top", "topright", "left", "center", "right",
             "bottomleft", "bottom", "bottomright"]
    return "\n".join(f'<rect id="{prefix}-{n}" x="{x0 + (i % 3) * s}" y="{y0 + (i // 3) * s}" '
                     f'width="{s}" height="{s}" fill="{color}"/>' for i, n in enumerate(names))


def build_aurorae(t):
    out = f"aurorae/{t['name']}"
    a, W, H = frame("decoration", 0, 0, t["title_active"], t["border_active"], t["shadow"], t["accent_top"])
    i, _, _ = frame("decoration-inactive", W + 10, 0, t["title_inactive"], t["border_inactive"], t["shadow"])
    mx = flat_frame("decoration-maximized", 0, H + 10, t["title_active"])
    mi = flat_frame("decoration-maximized-inactive", 20, H + 10, t["title_inactive"])
    tw, th = 2 * W + 10, H + 24
    write(f"{out}/decoration.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{th}" viewBox="0 0 {tw} {th}">\n'
          f'{a}\n{i}\n{mx}\n{mi}\n</svg>\n')

    # Buttons: 24x24 per state (same as ButtonWidth/ButtonHeight in the rc file,
    # so KSvg renders them 1:1). Straight lines are pixel-aligned fills to stay
    # crisp; diagonals use a 2 px stroke.
    S = 24
    states = ["active", "inactive", "hover", "pressed", "deactivated"]

    def fill(*rects):
        return "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{{fg}}"/>' for x, y, w, h in rects)

    def outline(x, y, w, h, th=2):
        return fill((x, y, w, th), (x, y + h - th, w, th), (x, y + th, th, h - 2 * th), (x + w - th, y + th, th, h - 2 * th))

    def stroke(d, width=2):
        return (f'<path d="{d}" fill="none" stroke="{{fg}}" stroke-width="{width}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>')

    def button(name, glyph, hover_bg, hover_fg=None, active_fg=None, active_bg=None):
        hover_fg = hover_fg or t["hover_fg"]
        els = []
        for k, st in enumerate(states):
            x = k * (S + 4)
            fg = {"active": active_fg or t["fg"], "inactive": t["fg_inactive"], "hover": hover_fg,
                  "pressed": hover_fg, "deactivated": t["fg_deactivated"]}[st]
            bg = ""
            if st == "active" and active_bg:
                bg = f'<circle cx="{x + S // 2}" cy="{S // 2}" r="11" fill="{active_bg}" fill-opacity="0.16"/>'
            if st in ("hover", "pressed"):
                op = "" if st == "hover" else ' fill-opacity="0.7"'
                bg = f'<circle cx="{x + S // 2}" cy="{S // 2}" r="11" fill="{hover_bg}"{op}/>'
            els.append(f'<g id="{st}-center"><rect x="{x}" y="0" width="{S}" height="{S}" fill="#000" fill-opacity="0"/>'
                       f'{bg}<g transform="translate({x},0)">{glyph.replace("{fg}", fg)}</g></g>')
        w = len(states) * (S + 4) - 4
        write(f"{out}/{name}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{S}" '
              f'viewBox="0 0 {w} {S}">\n' + "\n".join(els) + "\n</svg>\n")

    button("close", stroke("M8 8 L16 16 M16 8 L8 16"), RED, "#ffffff", active_fg=t["close_fg"], active_bg=RED)
    button("maximize", outline(7, 7, 10, 10), GREEN)
    button("restore", outline(6, 9, 9, 9) + fill((9, 6, 9, 2), (16, 8, 2, 7), (9, 8, 2, 1), (15, 13, 1, 2)), GREEN)
    button("minimize", fill((7, 14, 10, 2)), TEAL)
    button("alldesktops", outline(8, 8, 8, 8) + fill((11, 11, 2, 2)), TEAL)
    button("keepabove", fill((7, 7, 10, 2)) + stroke("M8 16 L12 12 L16 16"), TEAL)
    button("keepbelow", fill((7, 15, 10, 2)) + stroke("M8 8 L12 12 L16 8"), TEAL)
    button("shade", fill((7, 7, 10, 2)) + stroke("M8 12 L12 16 L16 12"), TEAL)
    button("help", stroke("M9.5 9.5 A2.5 2.5 0 1 1 13 11.8 C12.3 12.2 12 12.7 12 13.5") + fill((11, 16, 2, 2)), TEAL)

    # Metadata and configuration
    rgb = lambda h: ",".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))
    write(f"{out}/metadata.desktop", f"""[Desktop Entry]
Name={t['label']}
Comment={'Dark' if t['dark'] else 'Light'} window decoration with a green accent
X-KDE-PluginInfo-Author=Drizzy_07
X-KDE-PluginInfo-Name={t['name']}
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-License=GPL-2.0-or-later
X-KDE-PluginInfo-EnabledByDefault=true
""")
    write(f"{out}/{t['name']}rc", f"""[General]
ActiveTextColor={rgb(t['fg'])}
InactiveTextColor={rgb(t['fg_inactive'])}
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=120
Shadow=true

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=4
TitleEdgeBottom=4
TitleEdgeLeft=6
TitleEdgeRight=6
TitleEdgeTopMaximized=2
TitleEdgeBottomMaximized=2
TitleEdgeLeftMaximized=4
TitleEdgeRightMaximized=4
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight=24
ButtonWidth=24
ButtonHeight=24
ButtonSpacing=4
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop=14
PaddingBottom=14
PaddingLeft=14
PaddingRight=14
""")


# ---- Color scheme ------------------------------------------------------------
def color_scheme(t):
    c = t["colors"]

    def sec(name, bn, ba, fg=None, fga=None, fgi=None, link=None, neg=None, neu=None, pos=None):
        return f"""[{name}]
BackgroundAlternate={ba}
BackgroundNormal={bn}
DecorationFocus={c['focus']}
DecorationHover={c['hover']}
ForegroundActive={fga or c['active']}
ForegroundInactive={fgi or c['fgi']}
ForegroundLink={link or c['link']}
ForegroundNegative={neg or c['neg']}
ForegroundNeutral={neu or c['neu']}
ForegroundNormal={fg or c['fg']}
ForegroundPositive={pos or c['pos']}
ForegroundVisited={c['visited']}

"""
    light_fg = dict(fg="232,236,233", fga="115,186,37", fgi="150,160,153", link="53,185,171",
                    neg="232,72,85", neu="240,160,40", pos="115,186,37")
    s = """[ColorEffects:Disabled]
Color=56,56,56
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=112,111,110
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0

"""
    s += sec("Colors:Button", *c["button"])
    # Complementary is always a dark surface: light text in both variants
    s += sec("Colors:Complementary", *c["complementary"], **light_fg)
    s += sec("Colors:Header", *c["header"])
    s += sec("Colors:Header][Inactive", *c["header_inactive"])
    s += sec("Colors:Selection", "115,186,37", "84,140,28", fg="14,16,15", fga="14,16,15", fgi="40,60,30",
             link="10,70,64", neg="120,20,30", neu="110,60,0", pos="20,60,10")
    s += sec("Colors:Tooltip", *c["tooltip"])
    s += sec("Colors:View", *c["view"])
    s += sec("Colors:Window", *c["window"])
    wa, wf, wi, wif = c["wm"]
    s += f"""[General]
ColorScheme={t['name']}
Name={t['label']}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={wa}
activeBlend={wf}
activeForeground={wf}
inactiveBackground={wi}
inactiveBlend={wif}
inactiveForeground={wif}
"""
    write(f"color-schemes/{t['name']}.colors", s)
    write(f"desktoptheme/{t['name']}/colors", s)


# ---- Plasma theme: panel, dialogs and tasks ----------------------------------
# Colors come from the ColorScheme-* classes, which Plasma replaces with the
# active color scheme, so the same SVGs serve both VerdeNoche and VerdeDía.
STYLE = """<style type="text/css" id="current-color-scheme">
.ColorScheme-Text { color:#232629; }
.ColorScheme-Background { color:#eff0f1; }
.ColorScheme-Highlight { color:#3daee9; }
.ColorScheme-ButtonFocus { color:#3daee9; }
.ColorScheme-ButtonHover { color:#93cee9; }
.ColorScheme-PositiveText { color:#27ae60; }
.ColorScheme-NeutralText { color:#f67400; }
</style>"""


def _arc(cx, cy, r, a0, a1, n=12):
    """Points along an arc (degrees, clockwise in screen coordinates)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _poly(pts):
    return "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + " Z"


# orientation of each corner: (arc start angle, x sign, y sign)
CORNERS = {"topleft": (180, 1, 1), "topright": (270, -1, 1),
           "bottomright": (0, -1, -1), "bottomleft": (90, 1, -1)}


def _corner_paths(name, x, y, R):
    """Background (quarter disc) and 1 px ring for an R×R corner at (x, y)."""
    a0, _, _ = CORNERS[name]
    # arc center inside the piece
    cx = x + (R if name in ("topleft", "bottomleft") else 0)
    cy = y + (R if name in ("topleft", "topright") else 0)
    outer = _arc(cx, cy, R, a0, a0 + 90)
    inner = _arc(cx, cy, R - 1, a0 + 90, a0)
    bg = _poly(outer + [(cx, cy)])
    ring = _poly(outer + inner)
    return bg, ring


def _el(id_, body, x=None, y=None, w=None, h=None):
    """Group with an invisible rect that pins the exact element bounds."""
    bounds = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>' if w else ""
    return f'<g id="{id_}">{bounds}{body}</g>'


def _hint(id_, x, y, w, h):
    return f'<rect id="{id_}" x="{x}" y="{y}" width="{w}" height="{h}" fill="#ff00ff"/>'


def frame_svg(R, bg_op, border_cls, border_op, margin, shadow=10, shadow_op=0.28, thick=False):
    """Panel or dialog background: 9 pieces + mask + shadow + margin hints."""
    E = 32  # edge and center length
    out = []
    defs = []

    def bgfill(d):
        return f'<path d="{d}" class="ColorScheme-Background" fill="currentColor" opacity="{bg_op}"/>'

    def ring(d):
        return f'<path d="{d}" class="{border_cls}" fill="currentColor" opacity="{border_op}"/>'

    def frame(prefix, ox, oy, mask=False, square=False):
        pre = f"{prefix}-" if prefix else ""
        pos = {"topleft": (ox, oy), "top": (ox + R, oy), "topright": (ox + R + E, oy),
               "left": (ox, oy + R), "center": (ox + R, oy + R), "right": (ox + R + E, oy + R),
               "bottomleft": (ox, oy + R + E), "bottom": (ox + R, oy + R + E),
               "bottomright": (ox + R + E, oy + R + E)}
        for n, (x, y) in pos.items():
            if n in CORNERS and square:
                # square corner: background + border on both outer sides
                lx = x if n in ("topleft", "bottomleft") else x + R - 1
                ly = y if n in ("topleft", "topright") else y + R - 1
                body = (f'<rect x="{x}" y="{y}" width="{R}" height="{R}" class="ColorScheme-Background" fill="currentColor" opacity="{bg_op}"/>'
                        f'<rect x="{x}" y="{ly}" width="{R}" height="1" class="{border_cls}" fill="currentColor" opacity="{border_op}"/>'
                        f'<rect x="{lx}" y="{y}" width="1" height="{R}" class="{border_cls}" fill="currentColor" opacity="{border_op}"/>')
                out.append(_el(pre + n, body, x, y, R, R))
            elif n in CORNERS:
                b, r = _corner_paths(n, x, y, R)
                body = (f'<path d="{b}" fill="#000"/>' if mask else bgfill(b) + ring(r))
                out.append(_el(pre + n, body, x, y, R, R))
            elif n == "center":
                body = f'<rect x="{x}" y="{y}" width="{E}" height="{E}" fill="#000"/>' if mask else \
                    f'<rect x="{x}" y="{y}" width="{E}" height="{E}" class="ColorScheme-Background" fill="currentColor" opacity="{bg_op}"/>'
                out.append(_el(pre + n, body, x, y, E, E))
            else:
                w, h = (E, R) if n in ("top", "bottom") else (R, E)
                if mask:
                    body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000"/>'
                else:
                    line = {"top": (x, y, w, 1), "bottom": (x, y + h - 1, w, 1),
                            "left": (x, y, 1, h), "right": (x + w - 1, y, 1, h)}[n]
                    body = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="ColorScheme-Background" fill="currentColor" opacity="{bg_op}"/>'
                            f'<rect x="{line[0]}" y="{line[1]}" width="{line[2]}" height="{line[3]}" class="{border_cls}" fill="currentColor" opacity="{border_op}"/>')
                out.append(_el(pre + n, body, x, y, w, h))

    frame("", 0, 0)
    W = 2 * R + E
    frame("mask", W + 8, 0, mask=True)
    # content margin hints
    hx = 2 * (W + 8)
    for i, side in enumerate(("top", "bottom", "left", "right")):
        out.append(_hint(f"hint-{side}-margin", hx + i * 8, 0, margin, margin))
        w, h = (margin, 1e-8) if side in ("top", "bottom") else (1e-8, margin)
        out.append(_hint(f"hint-{side}-inset", hx + i * 8, 12, w, h).replace("#ff00ff", "#00ff00"))
    # stretch (instead of tile) the edge pieces
    out.append(f'<rect id="hint-stretch-borders" x="{hx}" y="20" width="1" height="1" fill="#ff00ff"/>')
    if thick:
        # Plasma only uses "thick" to compute the panel margins
        out.append(f'<rect id="thick-center" x="{hx}" y="24" width="32" height="32" '
                   f'class="ColorScheme-Background" fill="currentColor" opacity="{bg_op}"/>')
        for i, side in enumerate(("top", "bottom", "left", "right")):
            out.append(_hint(f"thick-hint-{side}-margin", hx + 40 + i * 8, 24, 4, 8).replace("#ff00ff", "#800080"))

    # shadow: S+R pieces that leave the window interior uncovered
    S = shadow
    C = S + R
    sy = W + 16
    sp = {"topleft": (0, sy), "top": (C, sy), "topright": (C + E, sy),
          "left": (0, sy + C), "center": (C, sy + C), "right": (C + E, sy + C),
          "bottomleft": (0, sy + C + E), "bottom": (C, sy + C + E), "bottomright": (C + E, sy + C + E)}
    for n, (x, y) in sp.items():
        gid = f"sg-{n}"
        if n in CORNERS:
            # arc center = inner window corner
            cx = x + (C if n in ("topleft", "bottomleft") else 0)
            cy = y + (C if n in ("topleft", "topright") else 0)
            defs.append(f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{C}" gradientUnits="userSpaceOnUse">'
                        f'<stop offset="{R / C:.3f}" stop-color="#000" stop-opacity="{shadow_op}"/>'
                        f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
            a0 = CORNERS[n][0]
            sq = [(x, y), (x + C, y), (x + C, y + C), (x, y + C)]
            disc = _arc(cx, cy, R, a0 + 90, a0) + [(cx, cy)]
            d = _poly(sq) + " " + _poly(disc)
            out.append(_el(f"shadow-{n}", f'<path d="{d}" fill="url(#{gid})" fill-rule="evenodd"/>', x, y, C, C))
        elif n == "center":
            out.append(_el("shadow-center", "", x, y, E, E))
        else:
            w, h = (E, C) if n in ("top", "bottom") else (C, E)
            # shadow band on the outer side
            band = {"top": (x, y, w, S, 0, y + S, 0, y), "bottom": (x, y + R, w, S, 0, y + R, 0, y + C),
                    "left": (x, y, S, h, x + S, 0, x, 0), "right": (x + R, y, S, h, x + R, 0, x + C, 0)}[n]
            bx, by, bw, bh, x1, y1, x2, y2 = band
            defs.append(f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" gradientUnits="userSpaceOnUse">'
                        f'<stop offset="0" stop-color="#000" stop-opacity="{shadow_op}"/>'
                        f'<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>')
            out.append(_el(f"shadow-{n}", f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="url(#{gid})"/>', x, y, w, h))
    for i, side in enumerate(("top", "bottom", "left", "right")):
        w, h = (2, S) if side in ("top", "bottom") else (S, 2)
        out.append(_hint(f"shadow-hint-{side}-margin", 3 * C + E + 8 + i * 14, sy, w, h))
        out.append(_hint(f"shadow-hint-{side}-inset", 3 * C + E + 8 + i * 14, sy + 16, w, h).replace("#ff00ff", "#00ff00"))

    tw, th = max(hx + 80, 3 * C + E + 70), sy + 2 * C + E + 4
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{th}" viewBox="0 0 {tw} {th}">\n'
            f'<defs>{STYLE}{"".join(defs)}</defs>\n' + "\n".join(out) + "\n</svg>\n")


def tasks_svg():
    """Task indicators: rounded background + accent bar inset from the edges."""
    c = 6   # corners (background radius)
    E = 24
    states = {
        # state: (background class, bg opacity, pill class, pill opacity, pill length 0-1, thickness)
        "normal": ("ColorScheme-Text", 0.07, "ColorScheme-ButtonFocus", 0.9, 0.35, 3),
        "minimized": ("ColorScheme-Text", 0.03, "ColorScheme-Text", 0.45, 0.25, 3),
        "hover": ("ColorScheme-ButtonHover", 0.2, "ColorScheme-ButtonFocus", 1, 0.5, 3),
        "focus": ("ColorScheme-ButtonFocus", 0.24, "ColorScheme-ButtonFocus", 1, 0.7, 3),
        "attention": ("ColorScheme-NeutralText", 0.24, "ColorScheme-NeutralText", 1, 0.7, 3),
        "progress": ("ColorScheme-PositiveText", 0.24, "ColorScheme-PositiveText", 1, 0.7, 3),
    }
    # the pill sits on the screen-edge side, away from the panel's accent border
    locations = {"": "bottom", "north-": "top", "west-": "left", "east-": "right"}
    out = []
    W = 2 * c + E + 6
    for row, (st, (cls, bg_op, pcls, ln_op, frac, t)) in enumerate(states.items()):
        for col, (loc, side) in enumerate(locations.items()):
            ox, oy = col * W, row * W
            pre = f"{loc}{st}-"
            pos = {"topleft": (ox, oy), "top": (ox + c, oy), "topright": (ox + c + E, oy),
                   "left": (ox, oy + c), "center": (ox + c, oy + c), "right": (ox + c + E, oy + c),
                   "bottomleft": (ox, oy + c + E), "bottom": (ox + c, oy + c + E),
                   "bottomright": (ox + c + E, oy + c + E)}
            for n, (x, y) in pos.items():
                if n in CORNERS:
                    w = h = c
                    b, _ = _corner_paths(n, x, y, c)
                    body = f'<path d="{b}" class="{cls}" fill="currentColor" opacity="{bg_op}"/>' if bg_op else ""
                else:
                    w, h = (E, E) if n == "center" else ((E, c) if n in ("top", "bottom") else (c, E))
                    body = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{cls}" fill="currentColor" opacity="{bg_op}"/>'
                            if bg_op else "")
                    if n == side:
                        # short centered pill; the border is stretched, so it keeps its share of the width
                        L = round(E * frac)
                        off = (E - L) / 2
                        lx, ly, lw, lh = {"top": (x + off, y + 1, L, t), "bottom": (x + off, y + h - t - 1, L, t),
                                          "left": (x + 1, y + off, t, L), "right": (x + w - t - 1, y + off, t, L)}[n]
                        body += (f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="{t / 2}" '
                                 f'class="{pcls}" fill="currentColor" opacity="{ln_op}"/>')
                out.append(_el(pre + n, body, x, y, w, h))
    # task content margins
    hy = len(states) * W
    out.append('<rect id="hint-stretch-borders" x="120" y="%d" width="1" height="1" fill="#ff00ff"/>' % hy)
    for i, side in enumerate(("top", "bottom", "left", "right")):
        out.append(_hint(f"normal-hint-{side}-margin", i * 8, hy, 4, 4))
    # group indicator (task with several windows)
    for i, side in enumerate(("top", "bottom", "left", "right")):
        x, y = 40 + i * 16, hy
        arrow = {"top": "M3.5,6.5 L5.5,4.5 L7.5,6.5", "bottom": "M3.5,4.5 L5.5,6.5 L7.5,4.5",
                 "left": "M6.5,3.5 L4.5,5.5 L6.5,7.5", "right": "M4.5,3.5 L6.5,5.5 L4.5,7.5"}[side]
        out.append(_el(f"group-expander-{side}",
                       f'<circle cx="{x + 5.5}" cy="{y + 5.5}" r="5.5" fill="#000" opacity="0.25"/>'
                       f'<circle cx="{x + 5.5}" cy="{y + 5.5}" r="4.5" class="ColorScheme-ButtonFocus" fill="currentColor"/>'
                       f'<path d="{arrow}" transform="translate({x},{y})" fill="none" stroke="#0e100f" stroke-width="1.3" '
                       f'stroke-linecap="round" stroke-linejoin="round"/>', x, y, 11, 11))
    tw, th = 4 * W, hy + 16
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="{th}" viewBox="0 0 {tw} {th}">\n'
            f'<defs>{STYLE}</defs>\n' + "\n".join(out) + "\n</svg>\n")


# ---- Plasma controls: switch, slider, radio button, check marks ------------
def _svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'<defs>{STYLE}{defs}</defs>\n' + "\n".join(body) + "\n</svg>\n")


def _fill(cls, op):
    return f'class="{cls}" fill="currentColor" opacity="{op}"'


def round_frame(prefix, ox, oy, r, E, fill, border=None, pieces=None):
    """Rounded-rectangle FrameSvg pieces. fill/border: (class, opacity) or None.
    pieces: subset of piece names (e.g. left/center/right for a pill)."""
    pre = f"{prefix}-" if prefix else ""
    pos = {"topleft": (ox, oy), "top": (ox + r, oy), "topright": (ox + r + E, oy),
           "left": (ox, oy + r), "center": (ox + r, oy + r), "right": (ox + r + E, oy + r),
           "bottomleft": (ox, oy + r + E), "bottom": (ox + r, oy + r + E),
           "bottomright": (ox + r + E, oy + r + E)}
    out = []
    for n, (x, y) in pos.items():
        if pieces and n not in pieces:
            continue
        body = ""
        if n in CORNERS:
            w = h = r
            b, ring = _corner_paths(n, x, y, r)
            if fill:
                body += f'<path d="{b}" {_fill(*fill)}/>'
            if border:
                body += f'<path d="{ring}" {_fill(*border)}/>'
        else:
            w, h = (E, E) if n == "center" else ((E, r) if n in ("top", "bottom") else (r, E))
            if fill:
                body += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {_fill(*fill)}/>'
            if border and n != "center":
                lx, ly, lw, lh = {"top": (x, y, w, 1), "bottom": (x, y + h - 1, w, 1),
                                  "left": (x, y, 1, h), "right": (x + w - 1, y, 1, h)}[n]
                body += f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" {_fill(*border)}/>'
        out.append(_el(pre + n, body, x, y, w, h))
    return out


def _pill(prefix, ox, oy, h, E, fill, border=None):
    """Horizontal pill (left cap, center, right cap) of height h."""
    r = h / 2
    pre = f"{prefix}-"
    out = []
    for n, x in (("left", ox), ("center", ox + r), ("right", ox + r + E)):
        body = ""
        if n == "center":
            body += f'<rect x="{x}" y="{oy}" width="{E}" height="{h}" {_fill(*fill)}/>'
            if border:
                body += (f'<rect x="{x}" y="{oy}" width="{E}" height="1" {_fill(*border)}/>'
                         f'<rect x="{x}" y="{oy + h - 1}" width="{E}" height="1" {_fill(*border)}/>')
            out.append(_el(pre + n, body, x, oy, E, h))
            continue
        cx = x + r if n == "left" else x
        a0, a1 = (90, 270) if n == "left" else (-90, 90)
        outer = _arc(cx, oy + r, r, a0, a1, 24)
        body += f'<path d="{_poly(outer)}" {_fill(*fill)}/>'
        if border:
            inner = _arc(cx, oy + r, r - 1, a1, a0, 24)
            body += f'<path d="{_poly(outer + inner)}" {_fill(*border)}/>'
        out.append(_el(pre + n, body, x, oy, r, h))
    return out


def _circle(cx, cy, rad, cls, op=1, stroke=None):
    if stroke:
        return (f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="none" class="{cls}" stroke="currentColor" '
                f'stroke-width="{stroke}" opacity="{op}"/>')
    return f'<circle cx="{cx}" cy="{cy}" r="{rad}" {_fill(cls, op)}/>'


ACCENT = "ColorScheme-ButtonFocus"


def switch_svg():
    """Pill switch: 40×20 track, round knob that sits inside the track."""
    H, E = 20, 4
    out = _pill("inactive", 0, 0, H, E, ("ColorScheme-Text", 0.16), ("ColorScheme-Text", 0.22))
    out += _pill("active", 0, 30, H, E, (ACCENT, 1))
    out.append('<rect id="hint-stretch-borders" x="40" y="0" width="1" height="1" fill="#ff00ff"/>')
    out.append(_hint("hint-bar-size", 0, 60, 40, H))
    # knob element 22×20 so its center lines up with the track's end caps
    KW = 22
    knobs = {
        "handle": _circle(11, 10, 7, "ColorScheme-Text", 0.9),
        "handle-active": _circle(11, 10, 7, "ColorScheme-Background"),
        "handle-hover": _circle(11, 10, 7.5, "ColorScheme-Text") ,
        "handle-pressed": _circle(11, 10, 8, "ColorScheme-Text", 0.75),
        "handle-focus": _circle(11, 10, 9.25, ACCENT, 0.9, stroke=1.5),
        "handle-shadow": _circle(11, 10.5, 8, "ColorScheme-Background", 0.0),
    }
    for i, (n, c) in enumerate(knobs.items()):
        x = 50 + i * 26
        out.append(_el(n, f'<g transform="translate({x},0)">{c}</g>', x, 0, KW, H))
    return _svg(50 + len(knobs) * 26, 90, out)


def slider_svg():
    """Thin rounded groove with a green fill and a round green handle."""
    r, E = 2, 8
    out = round_frame("groove", 0, 0, r, E, ("ColorScheme-Text", 0.2))
    out += round_frame("groove-highlight", 20, 0, r, E, (ACCENT, 1))
    D = 20
    handles = {
        "slider-handle": _circle(10, 10, 7, ACCENT) + _circle(10, 10, 2.5, "ColorScheme-Background"),
        "slider-hover": _circle(10, 10, 9.5, ACCENT, 0.28),
        "slider-focus": _circle(10, 10, 8.75, ACCENT, 0.9, stroke=1.5),
        "slider-shadow": _circle(10, 10.5, 7.5, "ColorScheme-Background", 0.0),
    }
    for row, ori in enumerate(("horizontal", "vertical")):
        for i, (n, c) in enumerate(handles.items()):
            x, y = 50 + i * 24, row * 24
            out.append(_el(f"{ori}-{n}", f'<g transform="translate({x},{y})">{c}</g>', x, y, D, D))
    out.append(f'<circle id="hint-handle-size" cx="{50 + 4 * 24 + 10}" cy="10" r="10" fill="#ff00ff"/>')
    return _svg(50 + 5 * 24, 50, out)


def radiobutton_svg():
    S = 16
    items = {
        "normal": _circle(8, 8, 7.5, "ColorScheme-Background") + _circle(8, 8, 7, "ColorScheme-Text", 0.45, stroke=1),
        "checked": _circle(8, 8, 8, ACCENT),
        "symbol": _circle(8, 8, 3, "ColorScheme-Background"),
        "hover": _circle(8, 8, 7.25, ACCENT, 1, stroke=1.5),
        "focus": _circle(8, 8, 7.25, ACCENT, 1, stroke=1.5),
        "shadow": _circle(8, 8.5, 8, "ColorScheme-Background", 0.0),
    }
    out = []
    for i, (n, c) in enumerate(items.items()):
        x = i * 20
        out.append(_el(n, f'<g transform="translate({x},0)">{c}</g>', x, 0, S, S))
    out.append(f'<circle id="hint-size" cx="{len(items) * 20 + 8}" cy="8" r="8" fill="#ff00ff"/>')
    return _svg(len(items) * 20 + 20, 20, out)


def checkmarks_svg():
    """Check mark drawn in the accent color (over the button frame) and a radio dot."""
    check = (f'<path d="M4,8.5 L7,11.5 L12.5,5" fill="none" class="{ACCENT}" stroke="currentColor" '
             'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    dot = f'<circle cx="8" cy="24" r="3.5" {_fill(ACCENT, 1)}/>'
    return _svg(16, 32, [_el("checkbox", check, 0, 0, 16, 16), _el("radiobutton", dot, 0, 16, 16, 16)])


def viewitem_svg():
    """Highlight for list and menu items (Kickoff, tray, clipboard…)."""
    r, E = 6, 16
    W = 2 * r + E + 6
    states = {"normal": (0.14, 0.0), "hover": (0.16, 0.45),
              "selected": (0.26, 0.6), "selected+hover": (0.32, 0.75)}
    out = []
    for i, (n, (f_op, b_op)) in enumerate(states.items()):
        out += round_frame(n, i * W, 0, r, E, (ACCENT, f_op), (ACCENT, b_op) if b_op else None)
    out.append(f'<rect id="hint-stretch-borders" x="{4 * W}" y="0" width="1" height="1" fill="#ff00ff"/>')
    return _svg(4 * W + 4, W, out)



def build_plasma(t):
    base = f"desktoptheme/{t['name']}"
    panel = dict(R=8, border_cls="ColorScheme-Highlight", border_op=0.45, margin=4, thick=True)
    dialog = dict(R=10, border_cls="ColorScheme-Highlight", border_op=0.35, margin=4)
    write(f"{base}/widgets/panel-background.svg", frame_svg(bg_op=0.97, **panel))
    write(f"{base}/translucent/widgets/panel-background.svg", frame_svg(bg_op=0.78, **panel))
    # "solid" is what Plasma uses while the panel is opaque (e.g. with a maximized window)
    write(f"{base}/solid/widgets/panel-background.svg", frame_svg(bg_op=1, **panel))
    write(f"{base}/solid/dialogs/background.svg", frame_svg(bg_op=1, **dialog))
    write(f"{base}/dialogs/background.svg", frame_svg(bg_op=0.98, **dialog))
    write(f"{base}/translucent/dialogs/background.svg", frame_svg(bg_op=0.86, **dialog))
    write(f"{base}/widgets/tasks.svg", tasks_svg())
    # tooltips: same shape as popups, slightly smaller corners
    tooltip = dict(R=8, border_cls="ColorScheme-Highlight", border_op=0.4, margin=6, shadow=8, shadow_op=0.24)
    write(f"{base}/widgets/tooltip.svg", frame_svg(bg_op=0.98, **tooltip))
    write(f"{base}/solid/widgets/tooltip.svg", frame_svg(bg_op=1, **tooltip))
    write(f"{base}/widgets/switch.svg", switch_svg())
    write(f"{base}/widgets/slider.svg", slider_svg())
    write(f"{base}/widgets/radiobutton.svg", radiobutton_svg())
    write(f"{base}/widgets/checkmarks.svg", checkmarks_svg())
    write(f"{base}/widgets/viewitem.svg", viewitem_svg())


# ---- Logo (leaf inside a hexagon) --------------------------------------------
LOGO = f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="lg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{GREEN}"/><stop offset="1" stop-color="{TEAL}"/>
    </linearGradient>
  </defs>
  <path d="M128 14 L227 71 V185 L128 242 L29 185 V71 Z" fill="none" stroke="url(#lg)" stroke-width="10" stroke-linejoin="round"/>
  <path d="M82 176 C82 112 120 78 180 74 C178 138 144 174 82 176 Z" fill="url(#lg)"/>
  <path d="M82 176 C108 146 130 124 160 98" fill="none" stroke="{BG_DEEP}" stroke-width="7" stroke-linecap="round"/>
</svg>
"""


# ---- Wallpaper -----------------------------------------------------------------
def wallpaper(t, w, h):
    hexes = []
    # faint hexagon grid towards the bottom right corner
    r = h / 22
    dx = r * math.sqrt(3)
    for row in range(-1, 26):
        for col in range(-1, int(w / dx) + 2):
            cx = col * dx + (dx / 2 if row % 2 else 0)
            cy = row * r * 1.5
            d = math.hypot((w - cx) / w, (h - cy) / h)
            op = max(0.0, t["wp_hex_op"] - d * t["wp_hex_op"] * 1.19)
            if op <= 0.005:
                continue
            pts = " ".join(f"{cx + r*0.92*math.cos(math.radians(60*k+30)):.1f},"
                           f"{cy + r*0.92*math.sin(math.radians(60*k+30)):.1f}" for k in range(6))
            hexes.append(f'<polygon points="{pts}" fill="none" stroke="{t["wp_line"]}" '
                         f'stroke-opacity="{op:.3f}" stroke-width="{h/900:.2f}"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <radialGradient id="g1" cx="{w*0.78}" cy="{h*0.85}" r="{w*0.62}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['wp_glow']}"/><stop offset="0.55" stop-color="{t['wp_mid']}"/><stop offset="1" stop-color="{t['wp_base']}"/>
    </radialGradient>
    <radialGradient id="g2" cx="{w*0.12}" cy="{h*0.1}" r="{w*0.45}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['wp_corner']}" stop-opacity="{t['wp_corner_op']}"/><stop offset="1" stop-color="{t['wp_corner']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{TEAL}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{t['wp_line']}" stop-opacity="{t['wp_line_op']}"/>
      <stop offset="1" stop-color="{t['wp_line']}" stop-opacity="0.05"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#g1)"/>
  <rect width="{w}" height="{h}" fill="url(#g2)"/>
  {''.join(hexes)}
  <path d="M0 {h*0.78} C{w*0.25} {h*0.66} {w*0.45} {h*0.92} {w*0.7} {h*0.74} S{w*0.95} {h*0.6} {w} {h*0.64}"
        fill="none" stroke="url(#wave)" stroke-width="{h/360:.1f}"/>
  <path d="M0 {h*0.82} C{w*0.28} {h*0.72} {w*0.48} {h*0.95} {w*0.72} {h*0.79} S{w*0.95} {h*0.66} {w} {h*0.7}"
        fill="none" stroke="url(#wave)" stroke-opacity="0.5" stroke-width="{h/720:.1f}"/>
</svg>
"""


# ---- Plymouth boot splash (two-step module) --------------------------------------
PLYMOUTH = "plymouth/verdenoche"


def build_plymouth():
    out = PLYMOUTH
    S = 40      # throbber size
    frames = 30
    for i in range(frames):
        a = i * 360 / frames
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 40 40">
  <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient></defs>
  <circle cx="20" cy="20" r="16" fill="none" stroke="#ffffff" stroke-opacity="0.08" stroke-width="4"/>
  <path d="M20 4 A16 16 0 0 1 36 20" transform="rotate({a:.1f} 20 20)" fill="none"
        stroke="url(#g)" stroke-width="4" stroke-linecap="round"/>
</svg>"""
        write(f"assets/plymouth/throbber-{i + 1:04d}.svg", svg)
        render(f"assets/plymouth/throbber-{i + 1:04d}.svg", f"{out}/throbber-{i + 1:04d}.png", S, S)
        # two-step also expects a progress animation; reuse the same frames
        render(f"assets/plymouth/throbber-{i + 1:04d}.svg", f"{out}/animation-{i + 1:04d}.png", S, S)
    render("assets/logo.svg", f"{out}/watermark.png", 128, 128)
    write("assets/plymouth/entry.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="305" height="34">
  <rect x="0.5" y="0.5" width="304" height="33" rx="8" fill="#1a1d1b" stroke="{GREEN}" stroke-opacity="0.8"/>
</svg>""")
    write("assets/plymouth/bullet.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">
  <circle cx="5" cy="5" r="4" fill="{GREEN}"/></svg>""")
    write("assets/plymouth/lock.svg", f"""<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24">
  <path d="M7 10 V7.5 A5 5 0 0 1 17 7.5 V10" fill="none" stroke="{GREEN}" stroke-width="2"/>
  <rect x="5" y="10" width="14" height="11" rx="2.5" fill="{GREEN}"/>
  <circle cx="12" cy="15.5" r="1.6" fill="#0e100f"/></svg>""")
    for n, (w, h) in {"entry": (305, 34), "bullet": (10, 10), "lock": (24, 24)}.items():
        render(f"assets/plymouth/{n}.svg", f"{out}/{n}.png", w, h)
    write(f"{out}/verdenoche.plymouth", """[Plymouth Theme]
Name=VerdeNoche
Description=Dark boot splash with a green accent
ModuleName=two-step

[two-step]
Font=Noto Sans 12
TitleFont=Noto Sans Light 30
ImageDir=/usr/share/plymouth/themes/verdenoche
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.58
TitleHorizontalAlignment=.5
TitleVerticalAlignment=.30
HorizontalAlignment=.5
VerticalAlignment=.58
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.44
Transition=none
TransitionDuration=0.0
BackgroundStartColor=0x0e100f
BackgroundEndColor=0x0e100f
ProgressBarBackgroundColor=0x222623
ProgressBarForegroundColor=0x73ba25
MessageBelowAnimation=true

[boot-up]
UseEndAnimation=false

[shutdown]
UseEndAnimation=false

[reboot]
UseEndAnimation=false

[updates]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Installing Updates...
SubTitle=Do not turn off your computer

[system-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading System...
SubTitle=Do not turn off your computer

[firmware-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading Firmware...
SubTitle=Do not turn off your computer
""")


# ---- Kvantum theme ----------------------------------------------------------------
# Derived from the KvArc / KvArcDark themes shipped with Kvantum (GPL-3.0-or-later):
# bluish greys become green-tinted greys of the same lightness and the blue accent
# family becomes openSUSE green.
KVANTUM_BASE = "/usr/share/Kvantum"
KVANTUM = {
    "VerdeNoche": ("KvArcDark", {
        "window.color": "#1a1d1b", "base.color": "#121413", "alt.base.color": "#181b19",
        "button.color": "#282d2a", "light.color": "#3a403c", "mid.light.color": "#2a2f2b",
        "dark.color": "black", "mid.color": "#111312", "highlight.color": "#73ba25",
        "inactive.highlight.color": "#4e8a16", "text.color": "#e8ece9", "window.text.color": "#e8ece9",
        "button.text.color": "#e8ece9", "disabled.text.color": "#e8ece973", "tooltip.text.color": "#e8ece9",
        "highlight.text.color": "#0e100f", "link.color": "#35b9ab", "link.visited.color": "#a082dc",
        "progress.indicator.text.color": "#0e100f"}),
    "VerdeDia": ("KvArc", {
        "window.color": "#f2f5f2", "base.color": "#fcfdfc", "alt.base.color": "#f4f7f4",
        "button.color": "#ecf0ec", "light.color": "white", "mid.light.color": "#f0f3f0",
        "dark.color": "#c5cdc5", "mid.color": "#e0e6e0", "highlight.color": "#73ba25",
        "inactive.highlight.color": "#9ccf6a", "text.color": "#1c211e", "window.text.color": "#1c211e",
        "button.text.color": "#1c211e", "disabled.text.color": "#1c211e73", "tooltip.text.color": "#e8ece9",
        "highlight.text.color": "#0e100f", "link.color": "#0e6860", "link.visited.color": "#6e46aa",
        "progress.indicator.text.color": "#0e100f"}),
}
# Keys whose text sits on the accent color: dark text reads better on green
KVANTUM_ON_ACCENT = {"PanelButtonCommand": ("text.toggle.color",),
                     "ItemView": ("text.focus.color", "text.press.color", "text.toggle.color"),
                     "MenuItem": ("text.focus.color",), "MenuBarItem": ("text.focus.color",),
                     "Progressbar": ("text.focus.color", "text.press.color", "text.toggle.color")}
KVANTUM_ACCENT = {"#5294e2": "#73ba25", "#58acff": "#8fd13a", "#4693e6": "#6aad22",
                  "#3176bf": "#4e8a16", "#0582ff": "#5aa01c", "#5796e8": "#73ba25",
                  "#b74aff": "#35b9ab", "#009dff": "#35b9ab"}


def _green_tint(hexcol, grey_scale=1.0):
    """Map a colour into the theme: blue accents → green, bluish greys → green greys.

    grey_scale darkens the greys (Arc Dark is lighter than VerdeNoche)."""
    import colorsys
    h = hexcol.lower()
    if h[:7] in KVANTUM_ACCENT:
        return KVANTUM_ACCENT[h[:7]] + h[7:]
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    if sat > 0.45 and 0.5 < hue < 0.72:          # other saturated blues
        hue, sat = 88 / 360, min(sat, 0.65)
    elif sat <= 0.45:                             # greys (Arc's are slightly blue)
        hue, sat = 140 / 360, min(sat, 0.07)
        if light < 0.6:
            light *= grey_scale
    else:
        return hexcol
    r, g, b = colorsys.hls_to_rgb(hue, light, sat)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255)) + h[7:]


def build_kvantum():
    import re
    for name, (base, general) in KVANTUM.items():
        src = f"{KVANTUM_BASE}/{base}/{base}"
        if not os.path.exists(src + ".kvconfig"):
            print(f"warning: Kvantum base theme {base} not found, skipping {name}")
            continue
        svg = open(src + ".svg").read()
        k = 0.48 if base.endswith("Dark") else 1.0
        svg = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: _green_tint(m.group(0), k), svg)
        cfg, section = [], ""
        for line in open(src + ".kvconfig").read().splitlines():
            m = re.match(r"^\[(.+)\]$", line)
            if m:
                section = m.group(1)
            key = line.split("=", 1)[0]
            if section == "GeneralColors" and key in general:
                line = f"{key}={general[key]}"
            elif key in KVANTUM_ON_ACCENT.get(section, ()):
                line = f"{key}=#0e100f"
            else:
                line = re.sub(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?\b", lambda m: _green_tint(m.group(0), k), line)
            cfg.append(line)
        header = (f"# {name} — Kvantum theme derived from {base} (Kvantum, GPL-3.0-or-later)\n")
        write(f"kvantum/{name}/{name}.kvconfig", header + "\n".join(cfg) + "\n")
        write(f"kvantum/{name}/{name}.svg", svg)


# ---- Cursor theme -------------------------------------------------------------
# Derived from KDE's Breeze cursors (GPL-2.0-or-later): the black body becomes a
# very dark green and the busy/progress animation uses the theme accents.
# Produces both the scalable SVG cursors (Plasma 6 / Wayland) and classic
# Xcursor files (X11 / XWayland apps).
BREEZE_CURSORS = "/usr/share/icons/breeze_cursors"
CURSOR_THEME = "cursors/VerdeNoche-cursors"
CURSOR_BODY = "#1f3a10"
CURSOR_RECOLOR = {"#46a7ac": TEAL, "#d4497f": GREEN, "#3daee9": GREEN,
                  "#0d0d0d": CURSOR_BODY, "#0c0c0c": CURSOR_BODY, "#0a0a0a": CURSOR_BODY, "#070707": CURSOR_BODY}
CURSOR_SIZES = (12, 18, 24, 30, 36, 42, 48, 54, 60, 66, 72)   # nominal sizes, like Breeze
SVG_NS = "http://www.w3.org/2000/svg"


def recolor_cursor_svg(text):
    import xml.etree.ElementTree as ET
    ET.register_namespace("", SVG_NS)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    root = ET.fromstring(text)
    shapes = {f"{{{SVG_NS}}}{t}" for t in ("path", "rect", "circle", "ellipse", "polygon")}

    def walk(el, inherited):
        fill = el.get("fill")
        if fill and fill.lower() in CURSOR_RECOLOR:
            el.set("fill", CURSOR_RECOLOR[fill.lower()])
            fill = el.get("fill")
        eff = fill or inherited
        if (el.tag in shapes and eff is None and el.get("filter") is None
                and el.get("display") != "none" and el.get("id") != "hotspot"):
            el.set("fill", CURSOR_BODY)
        for ch in el:
            walk(ch, eff)

    walk(root, None)
    return ET.tostring(root, encoding="unicode")


def _png_rgba(path):
    """Minimal PNG decoder for the 8-bit RGBA, non-interlaced files ksvgtopng writes."""
    import struct
    import zlib
    data = open(path, "rb").read()
    pos, idat, w, h = 8, b"", 0, 0
    while pos < len(data):
        n, typ = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + n]
        if typ == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", chunk[:10])
            assert depth == 8 and ctype == 6, "expected 8-bit RGBA PNG"
        elif typ == b"IDAT":
            idat += chunk
        pos += 12 + n
    raw = zlib.decompress(idat)
    stride, out, prev = w * 4, bytearray(), bytearray(w * 4)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        out += line
        prev = line
    return w, h, bytes(out)


def _xcursor(images):
    """Encode [(nominal, w, h, xhot, yhot, delay, rgba)] as an Xcursor file."""
    import struct
    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(images))
    toc, chunks, offset = b"", b"", 16 + 12 * len(images)
    for nominal, w, h, xh, yh, delay, rgba in images:
        px = bytearray(w * h * 4)
        for i in range(0, len(rgba), 4):
            r, g, b, a = rgba[i:i + 4]
            # Xcursor wants premultiplied ARGB, little endian (B, G, R, A in memory)
            px[i:i + 4] = bytes((b * a // 255, g * a // 255, r * a // 255, a))
        chunk = struct.pack("<IIIIIIIII", 36, 0xfffd0002, nominal, 1, w, h, xh, yh, delay) + bytes(px)
        toc += struct.pack("<III", 0xfffd0002, nominal, offset)
        chunks += chunk
        offset += len(chunk)
    return header + toc + chunks


def build_cursors():
    import json
    import tempfile
    src = f"{BREEZE_CURSORS}/cursors_scalable"
    if not os.path.isdir(src) or not shutil.which("ksvgtopng"):
        print("warning: Breeze scalable cursors or ksvgtopng missing, skipping cursors")
        return
    out = os.path.join(ROOT, CURSOR_THEME)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(f"{out}/cursors_scalable")
    os.makedirs(f"{out}/cursors")
    tmp = tempfile.mkdtemp()
    for name in sorted(os.listdir(src)):
        sp = f"{src}/{name}"
        if os.path.islink(sp):
            os.symlink(os.readlink(sp), f"{out}/cursors_scalable/{name}")
            continue
        dst = f"{out}/cursors_scalable/{name}"
        os.makedirs(dst)
        meta = json.load(open(f"{sp}/metadata.json"))
        shutil.copy(f"{sp}/metadata.json", dst)
        for m in meta:
            svg = recolor_cursor_svg(open(f"{sp}/{m['filename']}").read())
            open(f"{dst}/{m['filename']}", "w").write(svg)
        # Xcursor: every nominal size, every animation frame
        images = []
        for size in CURSOR_SIZES:
            px = round(32 * size / 24)
            for m in meta:
                png = f"{tmp}/{name}-{size}.png"
                subprocess.run(["ksvgtopng", str(px), str(px), f"{dst}/{m['filename']}", png], check=True)
                w, h, rgba = _png_rgba(png)
                k = size / m["nominal_size"]
                images.append((size, w, h, math.floor(m["hotspot_x"] * k + 1e-3), math.floor(m["hotspot_y"] * k + 1e-3),
                               m.get("delay", 50), rgba))
        open(f"{out}/cursors/{name}", "wb").write(_xcursor(images))
    # Xcursor aliases mirror Breeze's symlinks
    for name in sorted(os.listdir(f"{BREEZE_CURSORS}/cursors")):
        sp = f"{BREEZE_CURSORS}/cursors/{name}"
        if os.path.islink(sp) and not os.path.exists(f"{out}/cursors/{name}"):
            os.symlink(os.readlink(sp), f"{out}/cursors/{name}")
    write(f"{CURSOR_THEME}/index.theme", """[Icon Theme]
Name=VerdeNoche Cursors
Comment=Breeze cursors with a dark green body and green accents
Inherits=breeze_cursors
""")
    shutil.rmtree(tmp, ignore_errors=True)


# ---- Icon theme: Breeze with two-tone green folders --------------------------
BREEZE_ICONS = "/usr/share/icons/breeze"
FOLDER_SIZES = ("32", "48", "64", "96")
FOLDER_TOP, FOLDER_BOTTOM, FOLDER_TAB = "#8acb3c", "#5e9f22", "#2c9a8e"
ICON_THEMES = {"VerdeNoche": ("VerdeNoche", "breeze-dark"), "VerdeDia": ("VerdeDía", "breeze")}


def _is_folder_icon(name):
    return name.startswith("folder") or name in ("user-home.svg", "inode-directory.svg")


def recolor_folder_svg(text):
    """Accent body -> vertical green gradient, darkened back/tab -> teal."""
    def fix(m):
        tag = m.group(0)
        if "ColorScheme-Accent" in tag:
            tag = re.sub(r"fill:currentColor", "fill:url(#verde-folder)", tag)
            tag = tag.replace('fill="currentColor"', 'fill="url(#verde-folder)"')
            tag = tag.replace("ColorScheme-Accent", "VerdeFolder")
        elif "class=" not in tag and not re.search(r"(?<![-\w])fill[:=]", tag):
            # the darkened back of the folder (style or attribute form)
            if re.search(r"fill-opacity:0?\.33", tag):
                tag = re.sub(r"fill-opacity:0?\.33", f"fill:{FOLDER_TAB};fill-opacity:1", tag)
            elif re.search(r'fill-opacity="0?\.33"', tag):
                tag = re.sub(r'fill-opacity="0?\.33"', f'fill="{FOLDER_TAB}"', tag)
        return tag
    out = re.sub(r"<(path|rect|circle|ellipse|polygon)\b[^>]*>", fix, text, flags=re.S)
    grad = (f'<defs><linearGradient id="verde-folder" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{FOLDER_TOP}"/><stop offset="1" stop-color="{FOLDER_BOTTOM}"/>'
            f'</linearGradient></defs>')
    return re.sub(r"(<svg\b[^>]*>)", lambda m: m.group(1) + grad, out, count=1, flags=re.S)


def _index_sections(path):
    """[dir] -> body lines of an icon theme index."""
    secs, cur = {}, None
    for line in open(path):
        line = line.rstrip("\n")
        m = re.match(r"\[(.+)\]$", line)
        if m:
            cur = m.group(1)
            secs[cur] = []
        elif cur and line and not line.startswith("#"):
            secs[cur].append(line)
    return secs


def build_icons():
    for theme, (label, parent) in ICON_THEMES.items():
        base = f"icons/{theme}"
        parent_dir = f"/usr/share/icons/{parent}"
        sections = _index_sections(f"{parent_dir}/index.theme")
        shutil.rmtree(os.path.join(ROOT, base), ignore_errors=True)
        dirs = []
        for ctx in ("places", "mimetypes"):
            for size in sorted(os.listdir(os.path.join(parent_dir, ctx))):
                big = size in FOLDER_SIZES
                # big folders come from Breeze and get recolored; small ones are the
                # monochrome Breeze(-Dark) icons, copied so they still win over the big ones
                src = os.path.join(BREEZE_ICONS if big else parent_dir, ctx, size)
                if not os.path.isdir(src) or f"{ctx}/{size}" not in sections:
                    continue
                done = set()
                names = sorted(os.listdir(src))
                for name in names:   # regular files first
                    f = os.path.join(src, name)
                    if os.path.islink(f) or not _is_folder_icon(name):
                        continue
                    text = open(f).read()
                    if big:
                        if "ColorScheme-Accent" not in text:
                            continue
                        text = recolor_folder_svg(text)
                    write(f"{base}/{ctx}/{size}/{name}", text)
                    done.add(name)
                for name in names:   # then links (kept as links when the target is ours)
                    f = os.path.join(src, name)
                    if not (os.path.islink(f) and _is_folder_icon(name)) or not os.path.exists(f):
                        continue
                    target = os.readlink(f)
                    dst = os.path.join(ROOT, base, ctx, size, name)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if "/" not in target and target in done:
                        os.symlink(target, dst)
                        done.add(name)
                        continue
                    text = open(os.path.realpath(f)).read()
                    if big:
                        if "ColorScheme-Accent" not in text:
                            continue
                        text = recolor_folder_svg(text)
                    write(f"{base}/{ctx}/{size}/{name}", text)
                    done.add(name)
                if done:
                    dirs.append(f"{ctx}/{size}")
        plain = [d for d in dirs if "@" not in d]
        scaled = [d for d in dirs if "@" in d]
        idx = [f"[Icon Theme]\nName={label}\n"
               f"Comment=Breeze icons with two-tone green folders\nInherits={parent},hicolor\n"
               f"Example=folder\nFollowsColorScheme=true\nDisplayDepth=32\n"
               f"Directories={','.join(plain)}\n"]
        if scaled:
            idx.append(f"ScaledDirectories={','.join(scaled)}\n")
        for d in dirs:
            idx.append(f"\n[{d}]\n" + "\n".join(sections[d]) + "\n")
        write(f"{base}/index.theme", "".join(idx))


# ---- Browser themes -----------------------------------------------------------
def _rgb(c):
    return [int(v) for v in c.split(",")]


def _hex(c):
    return "#%02x%02x%02x" % tuple(_rgb(c))


def _mix(a, b, f):
    """a + (b - a) * f for two "r,g,b" strings, as "r,g,b"."""
    return ",".join(str(round(x + (y - x) * f)) for x, y in zip(_rgb(a), _rgb(b)))


def browser_palette(t):
    c = t["colors"]
    accent = "115,186,37" if t["dark"] else "78,154,26"
    return {
        "frame": c["header"][0], "frame_inactive": c["header_inactive"][0],
        "toolbar": c["window"][1] if t["dark"] else c["view"][0],
        "field": c["view"][0] if t["dark"] else c["button"][0],
        "ntp": c["view"][0] if t["dark"] else c["window"][0],
        "fg": c["fg"], "fgi": c["fgi"], "accent": accent, "link": c["active"],
        "popup": c["window"][0], "hover": _mix(c["window"][0], accent, 0.18),
        "border": _mix(c["window"][0], c["fg"], 0.12),
    }


def chrome_theme(t):
    b = browser_palette(t)
    return json.dumps({
        "manifest_version": 3,
        "name": t["label"],
        "version": "1.1",
        "description": f"{t['label']}: openSUSE green {'dark' if t['dark'] else 'light'} theme, matching the KDE Plasma theme",
        "theme": {"colors": {
            "frame": _rgb(b["frame"]), "frame_inactive": _rgb(b["frame_inactive"]),
            "toolbar": _rgb(b["toolbar"]), "toolbar_text": _rgb(b["fg"]),
            "toolbar_button_icon": _rgb(b["fg"]),
            "tab_text": _rgb(b["fg"]), "tab_background_text": _rgb(b["fgi"]),
            "tab_background_text_inactive": _rgb(b["fgi"]),
            "bookmark_text": _rgb(b["fg"]),
            "omnibox_background": _rgb(b["field"]), "omnibox_text": _rgb(b["fg"]),
            "ntp_background": _rgb(b["ntp"]), "ntp_text": _rgb(b["fg"]), "ntp_link": _rgb(b["link"]),
            "ntp_header": _rgb(b["accent"]),
        }},
    }, indent=2, ensure_ascii=False) + "\n"


def firefox_colors(t):
    b = browser_palette(t)
    h = {k: _hex(v) for k, v in b.items()}
    return {
        "frame": h["frame"], "frame_inactive": h["frame_inactive"],
        "tab_background_text": h["fg"], "tab_text": h["fg"], "tab_selected": h["toolbar"],
        "tab_line": h["accent"], "tab_loading": h["accent"],
        "toolbar": h["toolbar"], "toolbar_text": h["fg"], "icons": h["fg"], "icons_attention": h["accent"],
        "toolbar_field": h["field"], "toolbar_field_text": h["fg"],
        "toolbar_field_focus": h["field"], "toolbar_field_text_focus": h["fg"],
        "toolbar_field_border": h["border"], "toolbar_field_border_focus": h["accent"],
        "toolbar_top_separator": h["frame"], "toolbar_bottom_separator": h["border"],
        "toolbar_vertical_separator": h["border"],
        "popup": h["popup"], "popup_text": h["fg"], "popup_border": h["border"],
        "popup_highlight": h["hover"], "popup_highlight_text": h["fg"],
        "sidebar": h["popup"], "sidebar_text": h["fg"], "sidebar_border": h["border"],
        "sidebar_highlight": h["accent"], "sidebar_highlight_text": "#0e100f",
        "ntp_background": h["ntp"], "ntp_text": h["fg"],
        "button_background_hover": h["hover"], "button_background_active": _hex(_mix(b["popup"], b["accent"], 0.3)),
        "focus_outline": h["accent"],
    }


def build_browsers():
    dark, light = THEMES[0], THEMES[1]
    for t in THEMES:
        write(f"browser/chrome/{t['name']}/manifest.json", chrome_theme(t))
    # Firefox: one theme; "dark_theme" is used when the system prefers a dark scheme
    write("browser/firefox/verdenoche/manifest.json", json.dumps({
        "manifest_version": 2,
        "name": "VerdeNoche / VerdeDía",
        "version": "1.1",
        "description": "openSUSE green theme matching the VerdeNoche / VerdeDía KDE Plasma theme; follows the system light/dark setting",
        "browser_specific_settings": {"gecko": {"id": "verdenoche@drizzy07x.github.io", "strict_min_version": "106.0"}},
        "theme": {"colors": firefox_colors(light)},
        "dark_theme": {"colors": firefox_colors(dark)},
    }, indent=2, ensure_ascii=False) + "\n")



def render(svg_rel, png_rel, w, h):
    if not shutil.which("ksvgtopng"):
        print("warning: ksvgtopng not found, skipping", png_rel)
        return
    out = os.path.join(ROOT, png_rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ksvgtopng", str(w), str(h), os.path.join(ROOT, svg_rel), out], check=True)


def main():
    write("assets/logo.svg", LOGO)
    write("look-and-feel/org.verdenoche.desktop/contents/splash/images/logo.svg", LOGO)
    write("sddm/verdenoche/logo.svg", LOGO)
    for t in THEMES:
        n = t["name"]
        build_aurorae(t)
        color_scheme(t)
        build_plasma(t)
        for (w, h, tag) in ((3840, 2160, ""), (1920, 1080, "-1080"), (800, 450, "-small")):
            write(f"assets/wallpaper-{n}{tag}.svg", wallpaper(t, w, h))
        # A single "Verde" wallpaper package: Plasma uses images_dark with dark schemes
        d = "images_dark" if t["dark"] else "images"
        render(f"assets/wallpaper-{n}.svg", f"wallpapers/Verde/contents/{d}/3840x2160.png", 3840, 2160)
        render(f"assets/wallpaper-{n}-1080.svg", f"wallpapers/Verde/contents/{d}/1920x1080.png", 1920, 1080)
        shot = "screenshot_dark.png" if t["dark"] else "screenshot.png"
        render(f"assets/wallpaper-{n}-small.svg", f"wallpapers/Verde/contents/{shot}", 800, 450)
    render("assets/wallpaper-VerdeNoche-1080.svg", "sddm/verdenoche/background.png", 1920, 1080)
    render("assets/wallpaper-VerdeNoche-1080.svg",
           "look-and-feel/org.verdenoche.desktop/contents/splash/images/background.png", 1920, 1080)
    build_plymouth()
    build_kvantum()
    build_icons()
    build_browsers()
    if "--no-cursors" not in sys.argv:
        build_cursors()
    print("done")


if __name__ == "__main__":
    main()
