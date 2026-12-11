"""Generate brigham4210 profile README assets (hero + project tiles)."""
import math, os, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1]
os.makedirs(f"{OUT}/assets/profile", exist_ok=True)

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
ACC = "#f28c28"   # basketball orange
BG = "#0e0e0e"
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def write(name, s):
    with open(f"{OUT}/assets/profile/{name}", "w") as f:
        f.write(s)


# ---------------------------------------------------------------- ASCII ball
def ball_frames(n=24, W=30, H=14):
    ramp = " .:-=+*o#%@"
    frames = []
    L = (-0.5, -0.6, 0.62)
    ln = math.sqrt(sum(c * c for c in L)); L = tuple(c / ln for c in L)
    for k in range(n):
        a = 2 * math.pi * k / n
        rows = []
        for j in range(H):
            row = []
            for i in range(W):
                x = (i + 0.5) / W * 2 - 1
                y = (j + 0.5) / H * 2 - 1
                r2 = x * x + y * y
                if r2 > 1:
                    row.append((" ", 0)); continue
                z = math.sqrt(1 - r2)
                b = 0.3 + 0.7 * max(0.0, x * L[0] + y * L[1] + z * L[2])
                # rotate point back into ball space (spin about vertical axis, tilted)
                t = 0.35
                yy = y * math.cos(t) - z * math.sin(t)
                zz = y * math.sin(t) + z * math.cos(t)
                px = x * math.cos(a) + zz * math.sin(a)
                pz = -x * math.sin(a) + zz * math.cos(a)
                py = yy
                seam = (abs(py) < 0.09 or abs(px) < 0.09
                        or abs(math.hypot(px, py) - 0.0 - 0.0) < 0 or
                        abs(abs(pz) - 0.55 - 0.25 * py * py) < 0.08)
                ch = ramp[min(len(ramp) - 1, int(b * (len(ramp) - 1) + 0.999))]
                if ch == " ":
                    ch = "."
                row.append((ch, 2 if seam else 1))
            rows.append(row)
        frames.append(rows)
    return frames



FONT = {
 "L": ["XX....","XX....","XX....","XX....","XX....","XXXXXX","XXXXXX"],
 "O": [".XXXX.","XX..XX","XX..XX","XX..XX","XX..XX","XX..XX",".XXXX."],
 "V": ["XX..XX","XX..XX","XX..XX","XX..XX",".XXXX.",".XXXX.","..XX.."],
 "E": ["XXXXXX","XX....","XX....","XXXXX.","XX....","XX....","XXXXXX"],
}


def love_frames(n=24, W=36, H=15):
    word = "LOVE"
    bm = ["." .join(FONT[c][r] for c in word) for r in range(7)]
    bw = len(bm[0])
    cx0, cw = 2, W - 2          # cloth columns (col 0-1 = pole)
    ch_ = 11                    # cloth height in rows
    top = (H - ch_) / 2
    mx = (cw - bw) // 2
    my = (ch_ - 7) // 2
    hi, lo = "%#&@", " .·:-"
    frames = []
    for k in range(n):
        ph = 2 * math.pi * k / n
        rows = [[(" ", 0)] * W for _ in range(H)]
        for j in range(H):
            rows[j][0] = ("|", 3) if j >= int(top) else ("o", 3) if j == int(top) - 1 else (" ", 0)
        for i in range(cw):
            amp = 1.0 * (i / cw) ** 0.8          # fixed at the pole, freer at the end
            wv = 0.24 * i - ph
            dy = amp * math.sin(wv)
            light = 0.5 + 0.5 * math.cos(wv)     # slope facing the light
            for j in range(H):
                v = j - top - dy
                if not (0 <= v < ch_):
                    continue
                r, c = int(v) - my, i - mx
                on = 0 <= r < 7 and 0 <= c < bw and bm[r][c] == "X"
                ramp = hi if on else lo
                chx = ramp[min(len(ramp) - 1, int(light * len(ramp)))]
                rows[j][cx0 + i] = (chx, 1 if on else 2)
        frames.append(rows)
    return frames


def ascii_group(frames, x0, y0, lh, dur):
    n = len(frames)
    step = 100 / n
    css = f"@keyframes bf{{0%,{step:.3f}%{{visibility:visible}}{step + 0.001:.3f}%,100%{{visibility:hidden}}}}"
    css += f".bf{{visibility:hidden;animation:bf {dur}s steps(1) infinite}}"
    out = []
    for k, rows in enumerate(frames):
        delay = -(dur * k / n) + dur  # positive offset ordering
        lines = []
        for j, row in enumerate(rows):
            spans, cur, buf = [], None, ""
            for ch, c in row:
                if c != cur and buf:
                    spans.append((cur, buf)); buf = ""
                cur = c; buf += ch
            if buf:
                spans.append((cur, buf))
            ts = "".join(
                f'<tspan class="c{c}">{esc(s)}</tspan>' if c else esc(s) for c, s in spans)
            lines.append(f'<text x="{x0}" y="{y0 + j * lh}" xml:space="preserve">{ts}</text>')
        out.append(f'<g class="bf" style="animation-delay:{-dur * k / n:.3f}s">{"".join(lines)}</g>')
    # first frame shown statically for reduced motion
    return css, "".join(out)


# ---------------------------------------------------------------- hero
def hero():
    W, Hh = 846, 378
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from minifig import minifig_frames
    frames = minifig_frames()
    bcss, bsvg = ascii_group(frames, 112, 104, 11.5, 4.0)
    css = f"""
text{{font-family:{MONO};font-size:13px;fill:#d6d6d6}}
.dim{{fill:#7a7a7a}} .acc{{fill:{ACC}}} .w{{fill:#fff}} .b{{font-weight:700}}
.c1{{fill:#f5cd2f}} .c2{{fill:{ACC}}} .c3{{fill:#4a8df0}} .c4{{fill:#f5f5f5}}
.ball text{{font-size:10.5px;letter-spacing:.6px}}
@keyframes type{{from{{width:0}}to{{width:120px}}}}
@keyframes show{{to{{opacity:1}}}}
@keyframes blink{{50%{{opacity:0}}}}
.cmdclip{{animation:type .9s steps(8) .3s both}}
.p{{opacity:0;animation:show .35s ease forwards}}
.cur{{animation:blink 1.06s steps(1) infinite}}
{bcss}
{RM}
@media (prefers-reduced-motion:reduce){{.bf{{visibility:hidden}}.bf:first-of-type{{visibility:visible}}.p{{opacity:1}}.cmdclip{{width:120px}}}}
"""
    px, py, pw, ph = 30, 74, 786, 232
    about = [
        ("About", "acc b"),
        ("SDET at FamilySearch. I test cloud apps from", ""),
        ("the API layer up to the UI, and I build my own", ""),
        ("models, 3D web pieces and Android apps.", ""),
        ("", ""),
        ("Stack", "acc b"),
        ("Python · JavaScript · TypeScript · Kotlin · Flask", ""),
        ("", ""),
        ("Lately", "acc b"),
    ]
    rx = 360
    rt = "".join(
        f'<text x="{rx}" y="{py + 30 + i * 18}" class="{c}">{esc(t)}</text>' for i, (t, c) in enumerate(about))
    lately_y = py + 30 + len(about) * 18
    rt += (f'<text x="{rx}" y="{lately_y}"><tspan class="acc">›</tspan> nba-trade-impact <tspan class="dim">net rating after a trade</tspan></text>'
           f'<text x="{rx}" y="{lately_y + 18}"><tspan class="acc">›</tspan> Dream <tspan class="dim">a house of 3D rooms in the browser</tspan></text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}" role="img" aria-label="A terminal window. A welcome panel for Brigham Chen, SDET at FamilySearch in Lehi, Utah, with a waving ASCII minifigure. Stack: Python, JavaScript, TypeScript, Kotlin, Flask."><title>Brigham Chen</title>
<defs><clipPath id="win"><rect x="5" y="0" width="836" height="374" rx="12"/></clipPath><clipPath id="cmd"><rect class="cmdclip" x="58" y="38" width="0" height="20"/></clipPath></defs>
<style>{css}</style>
<g clip-path="url(#win)">
<rect x="5" width="836" height="374" fill="{BG}"/>
<rect x="5" width="836" height="30" fill="#161616"/>
<circle cx="25" cy="15" r="5" fill="#ff5f57"/><circle cx="42" cy="15" r="5" fill="#febc2e"/><circle cx="59" cy="15" r="5" fill="#28c840"/>
<text x="423" y="19" text-anchor="middle" class="dim" style="font-size:12px">brigham@lehi: ~</text>
<text x="30" y="53"><tspan class="acc">❯</tspan></text>
<text x="48" y="53" class="dim">~</text>
<g clip-path="url(#cmd)"><text x="62" y="53" class="w">claude</text></g>
<g class="p" style="animation-delay:1.3s">
<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="none" stroke="{ACC}" stroke-opacity=".75"/>
<rect x="{px + 14}" y="{py - 8}" width="196" height="16" fill="{BG}"/>
<text x="{px + 20}" y="{py + 4}"><tspan class="acc">✻</tspan> <tspan class="w">Welcome back, Brigham</tspan></text>
<line x1="340" y1="{py + 16}" x2="340" y2="{py + ph - 16}" stroke="#2a2a2a"/>
<g class="ball">{bsvg}</g>
<text x="185" y="{py + ph - 22}" text-anchor="middle" class="dim">Brigham Chen · Lehi, UT</text>
</g>
<g class="p" style="animation-delay:1.7s">{rt}</g>
<g class="p" style="animation-delay:2.3s">
<rect x="{px}" y="322" width="{pw}" height="34" rx="6" fill="#151515" stroke="#262626"/>
<text x="{px + 14}" y="344"><tspan class="acc">&gt;</tspan> <tspan class="dim">try "predict the Lakers' net rating after the trade"</tspan></text>
<rect class="cur" x="472" y="332" width="8" height="15" fill="#d6d6d6"/>
</g>
</g></svg>'''
    write("hero.svg", svg)


# ---------------------------------------------------------------- tiles
def tile(name, w, title, desc, lang, lang_color, art, art_css="", label=None):
    iw = w - 10
    lines = desc if isinstance(desc, list) else [desc]
    dt = "".join(f'<text x="14" y="{104 + i * 15}" class="d">{esc(l)}</text>' for i, l in enumerate(lines))
    label = label or f"{title}: {' '.join(lines)}"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="140" viewBox="0 0 {w} 140" role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>
<defs><clipPath id="c"><rect width="{iw}" height="136" rx="14"/></clipPath></defs>
<style>.t{{font-family:{SANS};font-size:15px;font-weight:600;fill:#fff}}.d{{font-family:{SANS};font-size:11.5px;fill:#8c8c8c}}.l{{font-family:{SANS};font-size:10.5px;fill:#6b6b6b}}.m{{font-family:{MONO}}}{art_css}{RM}</style>
<g transform="translate(5 0)" clip-path="url(#c)">
<rect width="{iw}" height="136" fill="{BG}"/>
<rect x=".5" y=".5" width="{iw - 1}" height="135" rx="14" fill="none" stroke="#222"/>
<g>{art}</g>
<text x="14" y="88" class="t">{esc(title)}</text>
{dt}
<circle cx="{iw - 14 - 6 * len(lang) - 9}" cy="84" r="3.5" fill="{lang_color}"/>
<text x="{iw - 14}" y="88" text-anchor="end" class="l">{esc(lang)}</text>
</g></svg>'''
    write(name, svg)


def panel(w):  # art panel 14..(w-14) x 14..66
    return f'<rect x="14" y="14" width="{w - 28}" height="52" rx="8" fill="#161616"/>'


# nba-trade-impact: two teams' net rating bars shifting
def t_nba():
    w = 413
    bars = ""
    vals = [(3.1, -1.2), (2.4, 0.8), (-0.5, 1.9), (1.2, -0.3), (4.0, 2.2), (-1.8, 0.4), (0.9, 3.0), (2.0, -2.1), (-0.7, 1.1), (1.6, 0.2), (3.3, -0.9), (0.4, 2.6)]
    for i, (a, b) in enumerate(vals):
        x = 28 + i * 18
        ha, hb = abs(a) * 4, abs(b) * 4
        bars += (f'<rect x="{x}" y="{40 - ha if a > 0 else 40}" width="10" height="{ha}" rx="2" fill="{ACC}" class="bar" style="animation-delay:{i * .12:.2f}s;transform-origin:{x + 5}px 40px"/>')
    css = (".bar{animation:grow 3.6s ease-in-out infinite}"
           "@keyframes grow{0%,100%{transform:scaleY(.35)}45%,70%{transform:scaleY(1)}}"
           f".tk{{font-size:11px;fill:#d6d6d6}}.up{{fill:#4ade80}}.dn{{fill:#f87171}}"
           "@keyframes sw{0%,45%{opacity:1}50%,95%{opacity:0}100%{opacity:1}}.s1{animation:sw 6s infinite}.s2{animation:sw 6s 3s infinite;opacity:0}")
    art = panel(w) + '<line x1="24" y1="40" x2="244" y2="40" stroke="#333"/>' + bars
    art += (f'<g class="s1"><text x="262" y="35" class="m tk">LAL <tspan class="up">+2.8</tspan> NetRtg</text>'
            f'<text x="262" y="52" class="m tk">DAL <tspan class="dn">−1.4</tspan> NetRtg</text></g>'
            f'<g class="s2"><text x="262" y="35" class="m tk">BOS <tspan class="up">+1.1</tspan> NetRtg</text>'
            f'<text x="262" y="52" class="m tk">UTA <tspan class="dn">−0.6</tspan> NetRtg</text></g>')
    tile("tile-nba-trade-impact.svg", 423, "nba-trade-impact",
         ["Predicts each team's net rating change after a trade.", "RAPM + rotation simulator, backtested from 2012-13."],
         "Python", "#3572A5", art, css)


# Dream: floor plan rooms lighting up + roof lifting
def t_dream():
    w = 413
    rooms = [(40, 22, 60, 36, "Garage"), (104, 22, 54, 36, "Kitchen"), (162, 22, 50, 36, "Den"), (216, 22, 30, 18, "Closet"), (216, 44, 30, 14, "")]
    r = ""
    for i, (x, y, rw, rh, n) in enumerate(rooms):
        r += f'<rect x="{x}" y="{y}" width="{rw}" height="{rh}" fill="#1d1d1d" stroke="#3a3a3a" class="rm" style="animation-delay:{i * .7:.1f}s"/>'
        if n:
            r += f'<text x="{x + rw / 2}" y="{y + rh / 2 + 3}" text-anchor="middle" class="m rn">{n}</text>'
    css = (f".rm{{animation:lit 3.5s ease-in-out infinite}}@keyframes lit{{0%,100%{{fill:#1d1d1d}}20%,40%{{fill:{ACC};fill-opacity:.55}}}}"
           ".rn{font-size:7px;fill:#bbb}"
           "@keyframes lift{0%,30%{transform:translateY(0)}55%,80%{transform:translateY(-6px)}100%{transform:translateY(0)}}.roof{animation:lift 4s ease-in-out infinite}")
    # isometric dollhouse
    house = ('<g transform="translate(290 0)"><g class="roof"><path d="M10 34 L45 18 L80 34 L45 50 Z" fill="none" stroke="#f28c28" stroke-opacity=".8"/></g>'
             '<path d="M10 38 L45 54 L80 38 M10 38 L10 52 L45 66 L80 52 L80 38 M45 54 L45 66" fill="none" stroke="#555"/></g>')
    art = panel(w) + '<rect x="36" y="18" width="214" height="44" fill="none" stroke="#555" stroke-width="1.5"/>' + r + house
    tile("tile-dream.svg", 423, "Dream",
         ["A house of interactive 3D rooms you can walk through", "in the browser: floor plan to dollhouse."],
         "JavaScript", "#f1e05a", art, css)


def t_price():
    w = 201
    css = ("@keyframes roll{0%{transform:translateY(0)}100%{transform:translateY(-60px)}}"
           ".dg{animation:roll 2.4s steps(4) infinite}.pr{font-size:15px;fill:#fff}")
    digits = "".join(f'<text x="96" y="{46 + i * 15}" class="m pr">{d}</text>' for i, d in enumerate(["$412,000", "$389,500", "$455,900", "$401,250", "$412,000"]))
    art = (panel(w) + '<path d="M30 46 L48 30 L66 46 L66 60 L30 60 Z" fill="none" stroke="#f28c28"/>'
           '<rect x="44" y="50" width="8" height="10" fill="#f28c28" fill-opacity=".6"/>'
           '<clipPath id="pc"><rect x="90" y="32" width="96" height="17"/></clipPath>'
           f'<g clip-path="url(#pc)"><g class="dg">{digits}</g></g>')
    tile("tile-priceguesser.svg", 211, "PriceGuesser", ["Guess real Zillow listing prices.", "Flask web app + Android."], "Python", "#3572A5", art, css)


def t_subs():
    w = 201
    css = ("@keyframes tw{0%{width:0}60%,100%{width:120px}}.sw{animation:tw 3s steps(18) infinite}.sb{font-size:10px;fill:#fff}")
    art = (panel(w) + '<rect x="24" y="20" width="153" height="42" rx="4" fill="#0a0a0a" stroke="#2a2a2a"/>'
           '<path d="M92 28 L106 36 L92 44 Z" fill="#555"/>'
           '<clipPath id="sc"><rect class="sw" x="40" y="46" width="0" height="14"/></clipPath>'
           '<rect x="38" y="47" width="124" height="12" fill="#000" fill-opacity=".7"/>'
           '<g clip-path="url(#sc)"><text x="100" y="56" text-anchor="middle" class="sb">I want to burn subtitles</text></g>')
    tile("tile-subtitle-burner.svg", 211, "Subtitle Burner", ["Burn SRT subtitles into MP4s.", "CLI and web UI."], "Python", "#3572A5", art, css)


def t_logo():
    w = 201
    keys = ""
    k = 0
    for row, (n, off) in enumerate([(10, 0), (9, 5), (7, 12)]):
        for i in range(n):
            x, y = 26 + off + i * 15, 20 + row * 14
            keys += f'<rect x="{x}" y="{y}" width="12" height="11" rx="2" fill="#262626" class="ky" style="animation-delay:{(k * 7 % 26) * .15:.2f}s"/>'
            k += 1
    css = f".ky{{animation:kp 3.9s infinite}}@keyframes kp{{0%,8%{{fill:{ACC}}}16%,100%{{fill:#262626}}}}"
    tile("tile-logoboard.svg", 211, "Logoboard", ["Keyboard keys you skin with", "your own images, by topic."], "JavaScript", "#f1e05a", panel(w) + keys, css)


def t_qr():
    w = 201
    import random
    random.seed(7)
    cells = ""
    n, s = 15, 3
    ox, oy = 78, 18
    for j in range(n):
        for i in range(n):
            finder = any(fx <= i < fx + 5 and fy <= j < fy + 5 for fx, fy in [(0, 0), (n - 5, 0), (0, n - 5)])
            if finder:
                fx = 0 if i < 5 else n - 5
                fy = 0 if j < 5 else n - 5
                di, dj = i - fx, j - fy
                on = di in (0, 4) or dj in (0, 4) or (1 < di < 3 and 1 < dj < 3) or (di == 2 and dj == 2)
            else:
                on = random.random() < 0.45
            if on:
                cells += f'<rect x="{ox + i * s}" y="{oy + j * s}" width="{s}" height="{s}" fill="#e5e5e5"/>'
    css = "@keyframes sc{0%,100%{transform:translateY(0)}50%{transform:translateY(42px)}}.scan{animation:sc 2.6s ease-in-out infinite}"
    art = panel(w) + cells + f'<rect class="scan" x="72" y="17" width="57" height="2" fill="{ACC}" fill-opacity=".9"/>'
    tile("tile-qr-coder.svg", 211, "QR_coder", ["Make QR codes in the browser."], "JavaScript", "#f1e05a", art, css)



def t_plate():
    w = 413
    plates = [("UTAH", "BRIGHAM", "#f4f1ea", "#1f3a68"), ("CALIFORNIA", "QA 4 LIFE", "#ffffff", "#1d3f8f"), ("NEW YORK", "NBA FAN", "#f3c64a", "#13294b")]
    n = len(plates)
    g = ""
    for k, (st, txt, bg, fg) in enumerate(plates):
        g += (f'<g class="pl" style="animation-delay:{k * 2.5}s">'
              f'<rect x="132" y="17" width="150" height="46" rx="6" fill="{bg}" stroke="#888"/>'
              f'<rect x="136" y="21" width="142" height="38" rx="4" fill="none" stroke="{fg}" stroke-opacity=".35"/>'
              f'<text x="207" y="31" text-anchor="middle" class="ps" fill="{fg}">{st}</text>'
              f'<text x="207" y="54" text-anchor="middle" class="m pt" fill="{fg}">{txt}</text></g>')
    css = (".pl{opacity:0;animation:pf 7.5s infinite}"
           "@keyframes pf{0%{opacity:0;transform:translateY(4px)}4%,30%{opacity:1;transform:translateY(0)}34%,100%{opacity:0}}"
           f".ps{{font-family:{SANS};font-size:8px;font-weight:700;letter-spacing:1.5px}}.pt{{font-size:19px;font-weight:700;letter-spacing:1px}}"
           "@media (prefers-reduced-motion:reduce){.pl:first-of-type{opacity:1}}")
    bolts = '<circle cx="142" cy="24" r="1.5" fill="#999"/><circle cx="272" cy="24" r="1.5" fill="#999"/>'
    tile("tile-platestudio.svg", 423, "Vanity Plate Studio",
         ["Mock up US vanity license plates for all 50 states", "plus DC, each with its own colors and slogan."],
         "JavaScript", "#f1e05a", panel(w) + g, css)


def t_hobby():
    w = 201
    css = (f".cd{{animation:fl 3s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}"
           "@keyframes fl{0%,35%{transform:scaleX(1)}50%{transform:scaleX(0)}65%,100%{transform:scaleX(1)}}"
           ".bk{animation:bk 3s steps(1) infinite}@keyframes bk{0%,49%{opacity:0}50%,100%{opacity:1}}"
           ".ft{animation:bk 3s steps(1) infinite reverse}")
    phone = '<rect x="78" y="17" width="44" height="46" rx="6" fill="#0a0a0a" stroke="#3a3a3a"/>'
    side = (f'<rect x="44" y="26" width="22" height="30" rx="3" fill="#1f1f1f" stroke="#333" transform="rotate(-10 55 41)"/>'
            f'<rect x="134" y="26" width="22" height="30" rx="3" fill="#1f1f1f" stroke="#333" transform="rotate(10 145 41)"/>')
    card = (f'<g class="cd"><rect x="88" y="22" width="24" height="34" rx="3" fill="#1b1b1b" stroke="{ACC}"/>'
            f'<g class="ft"><circle cx="100" cy="35" r="5" fill="{ACC}" fill-opacity=".7"/><rect x="92" y="45" width="16" height="2" rx="1" fill="#777"/><rect x="94" y="50" width="12" height="2" rx="1" fill="#555"/></g>'
            f'<g class="bk"><path d="M93 27 L107 51 M107 27 L93 51" stroke="{ACC}" stroke-opacity=".5"/></g></g>')
    tile("tile-hobbycards.svg", 211, "HobbyCards", ["Make hobby cards and swap them", "by tapping phones or a QR scan."], "Kotlin", "#A97BFF", panel(w) + side + phone + card, css)


hero(); t_plate(); t_hobby(); t_nba(); t_dream(); t_price(); t_logo(); t_qr()
print("ok")
