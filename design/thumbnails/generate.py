"""
Themeix blog featured-image generator.

Usage (from the repo root):
    python3 design/thumbnails/generate.py                 # build all
    python3 design/thumbnails/generate.py wordpress-vs-shopify

Writes design/thumbnails/<slug>.svg and public/content/images/2026/12/<slug>.webp
(rendered with sharp from node_modules).

House rules: 1200x600, no year in the image, Themeix logo, bold condensed
headline banners. Each post gets its own layout + hero illustration so the
series doesn't look like copies of one template.
"""
import math, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_IMG = os.path.join(ROOT, 'public/content/images/2026/12')
OUT_SVG = os.path.join(ROOT, 'design/thumbnails')

C = 'font-family="Helvetica Neue" font-weight="900" font-stretch="condensed"'
SANS = 'font-family="Helvetica Neue, Helvetica, Arial, sans-serif"'
BLUE, NAVY, DEEP, YEL, CYAN = '#1e40ff', '#0a1a8c', '#05105e', '#facc15', '#22d3ee'

def esc(t):
    return t.replace('&', '&amp;')

def tw(text, size):
    """Approximate width of Helvetica Neue Condensed Black caps."""
    return sum(0.28 if ch == ' ' else 0.66 if ch in 'MW' else 0.55 for ch in text) * size

def logo(x=62, y=40, scale=0.8):
    svg = open(os.path.join(ROOT, 'public/images/themeix-logo.svg')).read()
    inner = re.search(r'<svg[^>]*>(.*)</svg>', svg, re.S).group(1).replace('#001F3F', '#FFFFFF')
    return f'<g transform="translate({x},{y}) scale({scale})">{inner}</g>'

# ------------------------------------------------------------------ headline
def headline(lines, x=60, y_top=None, align='left', max_w=560, accent='white'):
    """
    lines: (text, kind), kind in big | hl | small | dark
      big   = white text with shadow, no banner
      hl    = highlight banner (white / yellow / cyan via `accent`)
      small = small navy connector banner
      dark  = navy banner with big white text
    align: left | right | center (x = left edge, right edge or centre)
    """
    base = {'big': 100, 'hl': 100, 'small': 44, 'dark': 90}
    gap = {'big': 0, 'hl': 12, 'small': 12, 'dark': 12}
    hl_fill = {'white': '#ffffff', 'yellow': YEL, 'cyan': CYAN}[accent]
    hl_text = '#1736ea' if accent == 'white' else NAVY
    rows = []
    for raw, kind in lines:
        size = base[kind]
        if kind != 'small':
            size = min(size, max_w / max(tw(raw, 1), 0.01))
        h = {'big': size, 'hl': size * 1.04, 'small': 50, 'dark': size * 1.17}[kind]
        rows.append((raw, kind, size, h))
    total = sum(h + gap[k] for _, k, _, h in rows)
    y = (300 - total / 2 + 30) if y_top is None else y_top
    y0 = y
    out = []
    for raw, kind, size, h in rows:
        text = esc(raw)
        y += gap[kind]
        pad = {'big': 0, 'hl': 40, 'small': 36 + len(raw) * 2, 'dark': 44}[kind]
        bw = tw(raw, size) + pad
        x0 = x if align == 'left' else (x - bw if align == 'right' else x - bw / 2)
        tx = x0 + (pad / 2 if kind != 'big' else 0)
        if kind == 'big':
            b = y + size * 0.86
            out.append(f'<text x="{tx+5:.0f}" y="{b+7:.0f}" {C} font-size="{size:.0f}" fill="{NAVY}">{text}</text>')
            out.append(f'<text x="{tx:.0f}" y="{b:.0f}" {C} font-size="{size:.0f}" fill="#fff" stroke="{NAVY}" stroke-width="2" paint-order="stroke">{text}</text>')
        else:
            fill = {'hl': hl_fill, 'small': NAVY, 'dark': NAVY}[kind]
            out.append(f'<polygon points="{x0+8:.0f},{y:.0f} {x0+bw:.0f},{y:.0f} {x0+bw-8:.0f},{y+h:.0f} {x0:.0f},{y+h:.0f}" fill="{fill}" filter="url(#sh)"/>')
            if kind == 'hl':
                out.append(f'<text x="{tx:.0f}" y="{y+h*0.85:.0f}" {C} font-size="{size:.0f}" fill="{hl_text}">{text}</text>')
            elif kind == 'small':
                out.append(f'<text x="{tx:.0f}" y="{y+h*0.8:.0f}" {C} font-size="{size:.0f}" fill="#fff" letter-spacing="2">{text}</text>')
            else:
                b = y + h * 0.83
                out.append(f'<text x="{tx+5:.0f}" y="{b+6:.0f}" {C} font-size="{size:.0f}" fill="{DEEP}">{text}</text>')
                out.append(f'<text x="{tx:.0f}" y="{b:.0f}" {C} font-size="{size:.0f}" fill="#fff" stroke="{DEEP}" stroke-width="2" paint-order="stroke">{text}</text>')
        y += h
    # skew around the block's vertical centre so text stays roughly where placed
    cy = (y0 + y) / 2
    return f'<g transform="translate({0.158*cy:.0f},0) skewX(-9)">{"".join(out)}</g>', y

# ------------------------------------------------------------------ icon glyphs (white, ~44px)
W = 'fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round"'
G = {
 'globe': f'<circle r="20" {W}/><ellipse rx="8.5" ry="20" {W}/><line x1="-20" x2="20" {W}/>',
 'code': f'<path d="M-9 -14 L-22 0 L-9 14 M9 -14 L22 0 L9 14" {W} stroke-width="5"/>',
 'lock': '<rect x="-17" y="-4" width="34" height="27" rx="5" fill="#fff"/><path d="M-10 -4 V-12 a10 10 0 0 1 20 0 V-4" fill="none" stroke="#fff" stroke-width="5"/><circle cx="0" cy="8" r="4" fill="#1e40ff"/>',
 'server': f'<rect x="-20" y="-18" width="40" height="15" rx="4" {W}/><rect x="-20" y="4" width="40" height="15" rx="4" {W}/><circle cx="-11" cy="-10.5" r="2.5" fill="#fff"/><circle cx="-11" cy="11.5" r="2.5" fill="#fff"/>',
 'cart': f'<path d="M-22 -16 h7 l6 24 h22 l5 -17 h-30" {W}/><circle cx="-6" cy="16" r="3.5" fill="#fff"/><circle cx="12" cy="16" r="3.5" fill="#fff"/>',
 'bolt': '<path d="M4 -22 L-14 3 H0 L-4 22 L14 -3 H0 Z" fill="#fff"/>',
 'image': f'<rect x="-20" y="-16" width="40" height="32" rx="5" {W}/><path d="M-16 12 L-4 -1 L5 8 L10 3 L17 12" {W} stroke-width="3.5"/><circle cx="9" cy="-6" r="3.5" fill="#fff"/>',
 'plug': f'<path d="M-8 -20 V-9 M8 -20 V-9 M-14 -9 H14 V2 a14 14 0 0 1 -28 0 Z M0 16 V22" {W}/>',
 'user': f'<circle cy="-8" r="8" {W}/><path d="M-15 18 a15 15 0 0 1 30 0" {W}/>',
 'shield': f'<path d="M0 -21 L17 -14 V0 C17 11 9 18 0 22 C-9 18 -17 11 -17 0 V-14 Z" {W}/><path d="M-7 0 L-2 6 L8 -5" {W}/>',
 'check': f'<path d="M-15 0 L-4 11 L16 -11" {W} stroke-width="6"/>',
 'gear': f'<circle r="8" {W}/><path d="M0 -21 V-14 M0 14 V21 M-21 0 H-14 M14 0 H21 M-15 -15 L-10 -10 M10 10 L15 15 M15 -15 L10 -10 M-10 10 L-15 15" {W} stroke-width="5"/>',
 'dollar': f'<path d="M10 -11 a12 9 0 0 0 -20 2 c0 12 22 4 22 16 a12 9 0 0 1 -22 2 M0 -20 V20" {W}/>',
 'wp': '<text y="13" text-anchor="middle" font-family="Georgia, serif" font-weight="700" font-size="38" fill="#fff">W</text>',
 'bag': f'<path d="M-16 -8 H16 L14 20 H-14 Z" {W}/><path d="M-7 -8 V-12 a7 7 0 0 1 14 0 V-8" {W}/>',
 'clock': f'<circle r="20" {W}/><path d="M0 -10 V0 L8 6" {W}/>',
 'cursor': '<path d="M-10 -16 L14 6 L3 7 L9 19 L4 21 L-2 9 L-10 16 Z" fill="#fff" stroke="#0a1a8c" stroke-width="2.5" stroke-linejoin="round"/>',
}

def gl(name, x=0, y=0, s=1.0, sw=4.5):
    return f'<g transform="translate({x},{y}) scale({s})"><g stroke-width="{sw}">{G[name]}</g></g>'

def circ(cx, cy, r, glyph, fill=BLUE):
    return (f'<circle cx="{cx}" cy="{cy+5}" r="{r}" fill="{NAVY}" fill-opacity="0.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="#fff" stroke-width="5"/>' + gl(glyph, cx, cy, r / 42))

def pill(x, y, label, fill='#fff', color=BLUE, size=28):
    w = tw(label, size) + 56
    return (f'<g transform="translate({x},{y})" filter="url(#glowF)"><rect x="{-w/2:.0f}" y="-29" width="{w:.0f}" height="58" rx="29" fill="{fill}"/>'
            f'<text y="10" {C} font-size="{size}" fill="{color}" text-anchor="middle" letter-spacing="1">{esc(label)}</text></g>')

def dots(x, y, cols, rows, gap=16, r=2.4, op=0.35):
    return ''.join(f'<circle cx="{x+i*gap}" cy="{y+j*gap}" r="{r}" fill="#fff" fill-opacity="{op}"/>' for i in range(cols) for j in range(rows))

def sparkles(pts):
    out = ''
    for kind, x, y in pts:
        out += (f'<path d="M{x-7} {y} h14 M{x} {y-7} v14" stroke="#fff" stroke-width="3"/>' if kind == '+'
                else f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="#fff" stroke-width="3"/>')
    return out

# ------------------------------------------------------------------ hero illustrations
def hero_builder(x, y):
    """Website-builder UI: browser with block sidebar and a block being dragged in."""
    blocks = ''.join(f'<rect x="18" y="{70+i*44}" width="78" height="32" rx="8" fill="#e0e7ff"/>'
                     f'<rect x="30" y="{82+i*44}" width="40" height="8" rx="4" fill="#a5b4fc"/>' for i in range(5))
    return f'''<g transform="translate({x},{y})">
  <g filter="url(#sh)">
    <rect width="470" height="330" rx="22" fill="#fff"/>
    <rect width="470" height="46" rx="22" fill="#e8edff"/><rect y="24" width="470" height="22" fill="#e8edff"/>
    <circle cx="26" cy="23" r="7" fill="#ff5f57"/><circle cx="48" cy="23" r="7" fill="#febc2e"/><circle cx="70" cy="23" r="7" fill="#28c840"/>
    <rect x="100" y="14" width="250" height="18" rx="9" fill="#fff"/>
    <rect x="370" y="12" width="84" height="22" rx="11" fill="{BLUE}"/><text x="412" y="28" {SANS} font-size="12" font-weight="700" fill="#fff" text-anchor="middle">PUBLISH</text>
    <rect x="0" y="46" width="114" height="284" fill="#f5f7ff"/>{blocks}
    <rect x="134" y="66" width="316" height="104" rx="12" fill="{BLUE}"/>
    <rect x="154" y="88" width="170" height="16" rx="8" fill="#fff"/><rect x="154" y="114" width="120" height="10" rx="5" fill="#c7d2fe"/>
    <rect x="154" y="136" width="70" height="20" rx="10" fill="{YEL}"/>
    <rect x="134" y="186" width="96" height="74" rx="10" fill="#e0e7ff"/><rect x="244" y="186" width="96" height="74" rx="10" fill="#e0e7ff"/><rect x="354" y="186" width="96" height="74" rx="10" fill="#e0e7ff"/>
    <rect x="134" y="276" width="316" height="34" rx="10" fill="none" stroke="{BLUE}" stroke-width="3" stroke-dasharray="8 7"/>
  </g>
  <g transform="translate(200,252) rotate(-6)" filter="url(#sh)"><rect width="150" height="56" rx="12" fill="{YEL}"/><rect x="16" y="16" width="80" height="10" rx="5" fill="{NAVY}"/><rect x="16" y="32" width="56" height="8" rx="4" fill="#a16207"/></g>
  {gl('cursor', 352, 300, 1.6)}
</g>'''

def hero_vs_split(cx, y, left, right):
    """Two big cards with a lightning VS medal between. left/right = (glyph, label, sub)."""
    def big_card(x, glyph, label, sub, tilt):
        return (f'<g transform="translate({x},{y}) rotate({tilt})" filter="url(#sh)">'
                f'<rect width="250" height="200" rx="26" fill="#fff"/>'
                f'<circle cx="125" cy="78" r="50" fill="{BLUE}"/>{gl(glyph, 125, 78, 1.45)}'
                f'<text x="125" y="162" {C} font-size="34" fill="{NAVY}" text-anchor="middle">{esc(label)}</text>'
                f'<text x="125" y="186" {SANS} font-size="15" font-weight="600" fill="#64748b" text-anchor="middle">{esc(sub)}</text></g>')
    vs = (f'<g transform="translate({cx},{y+100})" filter="url(#glowF)"><polygon points="-14,-66 34,-66 8,-6 30,-6 -26,68 -6,6 -28,6" fill="{YEL}"/>'
          f'<circle r="46" fill="{NAVY}" stroke="#fff" stroke-width="5"/>'
          f'<text y="16" {C} font-size="44" fill="#fff" text-anchor="middle">VS</text></g>')
    return big_card(cx - 310, *left, -4) + big_card(cx + 60, *right, 4) + vs

def hero_cost_chart(x, y):
    """Falling cost bars with arrow, discount tag and coins."""
    hs = [200, 165, 125, 90, 50]
    bars = ''.join(f'<rect x="{34+i*72}" y="{270-h}" width="50" height="{h}" rx="10" fill="{"#ffffff" if i < 4 else YEL}"/>' for i, h in enumerate(hs))
    coins = ''.join(f'<ellipse cx="0" cy="{-i*14}" rx="40" ry="12" fill="#e9a91a"/><ellipse cx="0" cy="{-i*14-5}" rx="40" ry="12" fill="#fde047" stroke="#b97f0b" stroke-width="1.5"/>' for i in range(4))
    return f'''<g transform="translate({x},{y})">
  <g filter="url(#sh)"><rect width="420" height="300" rx="24" fill="{NAVY}" fill-opacity="0.75" stroke="#fff" stroke-opacity="0.35" stroke-width="2"/></g>
  <text x="30" y="44" {C} font-size="24" fill="#c7d2fe" letter-spacing="2">MONTHLY HOSTING BILL</text>
  {bars}
  <path d="M50 92 Q 200 100 335 232" fill="none" stroke="{YEL}" stroke-width="7" stroke-linecap="round"/>
  <path d="M316 230 L340 242 L342 214" fill="none" stroke="{YEL}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
  <g transform="translate(450,290)" filter="url(#sh)">{coins}</g>
  <g transform="translate(300,-30) rotate(12)" filter="url(#sh)"><path d="M0 0 H96 L120 26 L96 52 H0 Z" fill="#fff"/><circle cx="102" cy="26" r="6" fill="{BLUE}"/>
    <text x="48" y="37" {C} font-size="28" fill="#ef4444" text-anchor="middle">-60%</text></g>
</g>'''

def hero_speedometer(cx, cy):
    """Semicircle gauge, needle in the red zone, loading bar under it."""
    r = 170
    def pt(a, rad):
        return cx + rad*math.cos(math.radians(a)), cy - rad*math.sin(math.radians(a))
    def arc(a0, a1, col):
        p0, p1 = pt(a0, r), pt(a1, r)
        return f'<path d="M{p0[0]:.1f} {p0[1]:.1f} A{r} {r} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}" fill="none" stroke="{col}" stroke-width="38"/>'
    ticks = ''.join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#fff" stroke-width="4" stroke-opacity="0.7"/>' % (*pt(a, 122), *pt(a, 140)) for a in range(180, -1, -20))
    nx, ny = pt(158, 128)
    return f'''<g filter="url(#sh)">
  <path d="M{cx-215} {cy} A215 215 0 0 1 {cx+215} {cy} Z" fill="{NAVY}" fill-opacity="0.85"/>
  {arc(180, 120, '#ef4444')}{arc(120, 60, YEL)}{arc(60, 0, '#22c55e')}
</g>
{ticks}
<text x="{cx}" y="{cy-60}" {C} font-size="58" fill="#fff" text-anchor="middle">8.4s</text>
<text x="{cx}" y="{cy-30}" {C} font-size="18" fill="#fca5a5" text-anchor="middle" letter-spacing="3">LOAD TIME</text>
<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#fff" stroke-width="10" stroke-linecap="round"/>
<circle cx="{cx}" cy="{cy}" r="20" fill="#fff"/><circle cx="{cx}" cy="{cy}" r="8" fill="{BLUE}"/>
<g transform="translate({cx-230},{cy+30})" filter="url(#sh)"><rect width="460" height="58" rx="16" fill="#fff"/>
  <rect x="18" y="20" width="290" height="18" rx="9" fill="#e2e8f0"/><rect x="18" y="20" width="96" height="18" rx="9" fill="#ef4444"/>
  <text x="440" y="37" {C} font-size="22" fill="{NAVY}" text-anchor="end" letter-spacing="1">LOADING…</text></g>'''

def hero_server_rack(x, y):
    """Server rack with load meters and a crowd of visitors."""
    units = ''
    for i, ld in enumerate([0.92, 0.7, 0.45, 0.8]):
        col = '#ef4444' if ld > 0.85 else (YEL if ld > 0.6 else '#22c55e')
        units += (f'<rect x="22" y="{40+i*62}" width="196" height="48" rx="10" fill="#1e2a78"/>'
                  f'<circle cx="44" cy="{64+i*62}" r="6" fill="{col}"/><circle cx="62" cy="{64+i*62}" r="6" fill="#64748b"/>'
                  f'<rect x="84" y="{58+i*62}" width="116" height="12" rx="6" fill="#334155"/>'
                  f'<rect x="84" y="{58+i*62}" width="{116*ld:.0f}" height="12" rx="6" fill="{col}"/>')
    people = ''
    for i in range(6):
        px, py = 310 + (i % 3) * 64, 70 + (i // 3) * 78
        people += (f'<g transform="translate({px},{py})" filter="url(#sh)"><circle r="27" fill="#fff"/>'
                   f'<circle cy="-7" r="8" fill="none" stroke="{BLUE}" stroke-width="4"/>'
                   f'<path d="M-14 17 a14 14 0 0 1 28 0" fill="none" stroke="{BLUE}" stroke-width="4" stroke-linecap="round"/></g>')
    return f'''<g transform="translate({x},{y})">
  <g filter="url(#sh)"><rect width="240" height="300" rx="20" fill="{NAVY}" stroke="#fff" stroke-opacity="0.4" stroke-width="2"/>{units}</g>
  <g fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="8 8" stroke-opacity="0.8"><path d="M276 100 H248"/><path d="M276 178 H248"/></g>
  {people}
  <g transform="translate(300,238)" filter="url(#glowF)"><rect width="200" height="56" rx="28" fill="{YEL}"/>
    <text x="100" y="37" {C} font-size="26" fill="{NAVY}" text-anchor="middle" letter-spacing="1">CPU 92%</text></g>
</g>'''

def hero_pricing(x, y):
    """Two pricing plan cards: budget vs premium."""
    def plan(px, py, tilt, name, price, feats, premium):
        bg = BLUE if premium else '#fff'
        fg = '#fff' if premium else NAVY
        sub = '#c7d2fe' if premium else '#64748b'
        rows = ''
        for i, (txt, ok) in enumerate(feats):
            yy = 176 + i * 34
            rows += f'<circle cx="30" cy="{yy}" r="11" fill="{"#22c55e" if ok else "#ef4444"}"/>'
            rows += (f'<path d="M25 {yy} l4 4 l7 -8" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>' if ok
                     else f'<path d="M26 {yy-4} l8 8 M34 {yy-4} l-8 8" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
            rows += f'<text x="52" y="{yy+6}" {SANS} font-size="17" font-weight="600" fill="{fg}">{txt}</text>'
        crown = (f'<g transform="translate(200,10)"><circle r="30" fill="{YEL}" stroke="#fff" stroke-width="4"/>'
                 f'<g transform="scale(0.75)"><path d="M-20 12 L-22 -12 L-9 0 L0 -18 L9 0 L22 -12 L20 12 Z" fill="{NAVY}"/></g></g>') if premium else ''
        return (f'<g transform="translate({px},{py}) rotate({tilt})" filter="url(#sh)">'
                f'<rect width="230" height="320" rx="24" fill="{bg}" stroke="#fff" stroke-width="{4 if premium else 0}"/>'
                f'<text x="28" y="56" {C} font-size="30" fill="{fg}" letter-spacing="1">{name}</text>'
                f'<text x="28" y="122" {C} font-size="64" fill="{fg}">{price}</text>'
                f'<text x="{28 + tw(price, 64) + 6:.0f}" y="122" {C} font-size="22" fill="{sub}">/mo</text>'
                f'<line x1="28" y1="146" x2="202" y2="146" stroke="{sub}" stroke-opacity="0.5" stroke-width="2"/>{rows}{crown}</g>')
    return (plan(x, y + 30, -5, 'BUDGET', '$3', [('Shared server', True), ('Basic support', True), ('Daily backups', False), ('Staging site', False)], False)
            + plan(x + 225, y, 5, 'PREMIUM', '$40', [('Isolated server', True), ('Expert support', True), ('Daily backups', True), ('Staging site', True)], True))

def hero_migration(y):
    """Old server -> moving box on a dashed arc -> new server, full width."""
    def srv(x, label, good):
        led = '#22c55e' if good else '#ef4444'
        rows = ''.join(f'<rect x="20" y="{20+i*44}" width="160" height="32" rx="8" fill="#e0e7ff"/><circle cx="40" cy="{36+i*44}" r="6" fill="{led}"/>'
                       f'<rect x="58" y="{32+i*44}" width="{100 if good else 60}" height="8" rx="4" fill="#a5b4fc"/>' for i in range(3))
        return (f'<g transform="translate({x},{y})" filter="url(#sh)"><rect width="200" height="160" rx="20" fill="#fff"/>{rows}</g>'
                f'<g transform="translate({x+100},{y+194})"><rect x="-78" y="-22" width="156" height="44" rx="22" fill="{NAVY if good else "#334155"}"/>'
                f'<text y="9" {C} font-size="24" fill="#fff" text-anchor="middle" letter-spacing="2">{label}</text></g>')
    return f'''{srv(160, 'OLD HOST', False)}{srv(840, 'NEW HOST', True)}
<path d="M380 {y+50} Q 600 {y-80} 820 {y+50}" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="14 12"/>
<path d="M798 {y+34} L822 {y+54} L794 {y+62}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<g transform="translate(600,{y-6}) rotate(-6)" filter="url(#sh)">
  <rect x="-66" y="-52" width="132" height="100" rx="10" fill="#f59e0b"/><rect x="-66" y="-52" width="132" height="28" rx="10" fill="#fbbf24"/>
  <rect x="-12" y="-52" width="24" height="100" fill="#fde68a"/>
  <text y="30" {C} font-size="22" fill="#78350f" text-anchor="middle" letter-spacing="1">YOUR SITE</text></g>
{pill(600, y+150, 'NO DOWNTIME · NO LOST SEO', YEL, NAVY, 26)}'''

def hero_static_dynamic(x, y):
    """Static: stacked HTML files. Dynamic: database + gear."""
    files = ''.join(f'<g transform="translate({20+i*16},{20+i*16})"><rect width="130" height="160" rx="12" fill="#fff" stroke="#c7d2fe" stroke-width="2"/>'
                    f'<text x="65" y="46" {C} font-size="26" fill="{BLUE}" text-anchor="middle">HTML</text>'
                    f'<rect x="22" y="68" width="86" height="8" rx="4" fill="#c7d2fe"/><rect x="22" y="86" width="66" height="8" rx="4" fill="#c7d2fe"/><rect x="22" y="104" width="76" height="8" rx="4" fill="#c7d2fe"/></g>' for i in range(3))
    return f'''<g transform="translate({x},{y})">
  <g filter="url(#sh)">{files}</g>
  {gl('bolt', 120, 0, 1.3)}
  {pill(120, 290, 'STATIC', YEL, NAVY, 26)}
  <g transform="translate(300,30)" filter="url(#sh)">
    <path d="M10 40 V170 a75 24 0 0 0 150 0 V40" fill="#e0e7ff"/>
    <path d="M10 84 a75 24 0 0 0 150 0 M10 128 a75 24 0 0 0 150 0" fill="none" stroke="#a5b4fc" stroke-width="4"/>
    <ellipse cx="85" cy="40" rx="75" ry="24" fill="#fff" stroke="#a5b4fc" stroke-width="3"/>
  </g>
  <g transform="translate(480,190)"><circle r="42" fill="{BLUE}" stroke="#fff" stroke-width="5"/>{gl('gear', 0, 0, 1.2)}</g>
  {pill(385, 290, 'DYNAMIC', CYAN, NAVY, 26)}
</g>'''

# ------------------------------------------------------------------ frame
BG = {
 'blue':   ('#1a3cf0', '#1230d6', '#0a1c9e'),
 'indigo': ('#3a2fe0', '#2420b8', '#120d7a'),
 'deep':   ('#1438d8', '#0d27a8', '#061467'),
 'bright': ('#2a5bff', '#1a3ff0', '#0e26b8'),
}

def frame(content, tint='blue', glow=(930, 300)):
    a, b, c = BG[tint]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 1200 600">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="0.55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#6aa8ff" stop-opacity="0.55"/><stop offset="1" stop-color="#6aa8ff" stop-opacity="0"/></radialGradient>
  <linearGradient id="streak" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <filter id="sh" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#06117a" flood-opacity="0.55"/></filter>
  <filter id="glowF" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="1200" height="600" fill="url(#bg)"/>
<polygon points="380,0 520,0 230,600 90,600" fill="url(#streak)"/>
<polygon points="600,0 660,0 370,600 310,600" fill="url(#streak)"/>
<polygon points="1020,0 1100,0 810,600 730,600" fill="url(#streak)"/>
<circle cx="{glow[0]}" cy="{glow[1]}" r="300" fill="url(#glow)"/>
{content}
</svg>'''

# ------------------------------------------------------------------ posts (each a different layout)
def post_builders():          # text left, browser UI right
    h, _ = headline([('BEST WEBSITE', 'big'), ('BUILDERS', 'hl'), ('FOR SMALL', 'small'), ('BUSINESSES', 'dark')], max_w=520, accent='yellow')
    return frame(dots(1040, 520, 8, 4) + logo() + h + hero_builder(690, 150)
                 + pill(925, 92, '★ TOP 6 PLATFORMS') + sparkles([('+', 1160, 110), ('o', 660, 560)]),
                 tint='bright', glow=(920, 320))

def post_wp_shopify():        # centred headline on top, VS split below
    h, _ = headline([('WORDPRESS', 'big'), ('VS', 'small'), ('SHOPIFY', 'hl')], x=600, align='center', y_top=40, max_w=440)
    return frame(dots(40, 160, 6, 5) + dots(1070, 160, 7, 5) + logo(60, 40, 0.7) + h
                 + hero_vs_split(600, 360, ('wp', 'WOOCOMMERCE', 'You own it · more control'), ('bag', 'SHOPIFY', 'Hosted · less upkeep'))
                 + sparkles([('+', 110, 520), ('o', 1100, 330), ('+', 90, 330)]),
                 tint='indigo', glow=(600, 470))

def post_reduce_costs():      # chart left, text right
    h, _ = headline([('REDUCE YOUR', 'big'), ('HOSTING COSTS', 'hl'), ('10 PRACTICAL WAYS', 'small')], x=1130, align='right', max_w=520, accent='cyan')
    return frame(dots(40, 500, 7, 5) + logo(980, 40) + h + hero_cost_chart(60, 170)
                 + sparkles([('+', 560, 110), ('o', 620, 560)]),
                 tint='deep', glow=(300, 330))

def post_slow():              # text left, speedometer right
    h, _ = headline([('WHY IS MY', 'big'), ('WEBSITE', 'hl'), ('SO SLOW?', 'dark'), ('12 REASONS & FIXES', 'small')], max_w=480)
    return frame(dots(1020, 40, 8, 4) + logo() + h + hero_speedometer(900, 390)
                 + circ(1125, 120, 36, 'image') + circ(690, 120, 34, 'plug') + circ(900, 80, 34, 'clock', fill='#ef4444')
                 + sparkles([('+', 1150, 540), ('o', 650, 545)]),
                 tint='blue', glow=(900, 330))

def post_traffic():           # rack + crowd left, text right
    h, _ = headline([('HOW MUCH', 'big'), ('TRAFFIC', 'hl'), ('CAN SHARED HOSTING', 'small'), ('HANDLE?', 'dark')], x=1130, align='right', max_w=480, accent='yellow')
    return frame(dots(580, 40, 6, 4) + logo(980, 40) + h + hero_server_rack(60, 160)
                 + sparkles([('+', 600, 545), ('o', 80, 110)]),
                 tint='indigo', glow=(330, 300))

def post_cheap_premium():     # text left, pricing cards right
    h, _ = headline([('CHEAP', 'big'), ('VS', 'small'), ('PREMIUM', 'hl'), ('HOSTING', 'dark')], max_w=440, accent='yellow')
    return frame(dots(40, 520, 7, 4) + logo() + h + hero_pricing(670, 160)
                 + pill(905, 92, "WHAT'S THE DIFFERENCE?") + sparkles([('+', 1165, 300), ('o', 630, 545)]),
                 tint='deep', glow=(890, 330))

def post_move():              # centred headline, full-width migration scene
    h, _ = headline([('MOVE YOUR WEBSITE', 'big'), ('TO A NEW HOST', 'hl')], x=600, align='center', y_top=40, max_w=700, accent='cyan')
    return frame(dots(40, 300, 6, 5) + dots(1080, 300, 6, 5) + logo(60, 540, 0.7) + h + hero_migration(310)
                 + sparkles([('+', 100, 250), ('o', 1110, 250)]),
                 tint='bright', glow=(600, 420))

def post_static_dynamic():    # diagram left, text right
    h, _ = headline([('STATIC', 'big'), ('VS', 'small'), ('DYNAMIC', 'hl'), ('WEBSITES', 'dark')], x=1130, align='right', max_w=420)
    return frame(dots(580, 520, 6, 4) + logo(980, 40) + h + hero_static_dynamic(60, 140)
                 + sparkles([('+', 610, 110), ('o', 90, 560)]),
                 tint='blue', glow=(330, 300))

POSTS = {
 'best-website-builders-for-small-businesses': post_builders,
 'wordpress-vs-shopify': post_wp_shopify,
 'how-to-reduce-website-hosting-costs': post_reduce_costs,
 'why-is-my-website-so-slow': post_slow,
 'how-much-traffic-can-shared-hosting-handle': post_traffic,
 'cheap-hosting-vs-premium-hosting': post_cheap_premium,
 'how-to-move-your-website-to-a-new-hosting-provider': post_move,
 'static-website-vs-dynamic-website': post_static_dynamic,
}

def build(slug):
    svg = POSTS[slug]()
    svg_path = os.path.join(OUT_SVG, f'{slug}.svg')
    open(svg_path, 'w').write(svg)
    out = os.path.join(OUT_IMG, f'{slug}.webp')
    js = (f"require('sharp')({svg_path!r},{{density:144}}).resize(1200,600)"
          f".webp({{quality:88}}).toFile({out!r}).then(i=>console.log({slug!r},i.size))")
    subprocess.run(['node', '-e', js], check=True, cwd=ROOT)

if __name__ == '__main__':
    for slug in (sys.argv[1:] or POSTS):
        build(slug)
