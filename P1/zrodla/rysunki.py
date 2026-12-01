#!/usr/bin/env python3
"""Rysunki do sprawozdania P1 generowane z plików modeli (.bpmn, .archimate).
Elementy, połączenia i układ pochodzą z plików; ściskane są tylko puste odstępy."""
import math, os, subprocess, xml.etree.ElementTree as E
from xml.sax.saxutils import escape
P1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(P1, 'rysunki')
FONT = 'Liberation Sans'
tag = lambda e: e.tag.split('}')[1]

def wrap(s, w, fs):
    n = max(1, w / (fs * .52)); out = []
    for word in s.split():
        if out and len(out[-1]) + 1 + len(word) <= n: out[-1] += ' ' + word
        else: out.append(word)
    return out

def text(x, y, lines, fs, anchor='middle', style=''):
    """Tekst wyśrodkowany pionowo w punkcie y, z białą obwódką."""
    y0 = y - (len(lines) - 1) * fs * 1.12 / 2 + fs * .35
    return ''.join(f'<text x="{x:.1f}" y="{y0 + i*fs*1.12:.1f}" font-family="{FONT}" font-size="{fs}" '
                   f'text-anchor="{anchor}" {style}>{escape(l)}</text>' for i, l in enumerate(lines))
HALO = 'paint-order="stroke" stroke="#fff" stroke-width="5" stroke-linejoin="round"'

def save(name, body, x, y, w, h, defs=''):
    svg = os.path.join(OUT, name + '.svg')
    open(svg, 'w', encoding='utf8').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.0f} {y:.0f} {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}">'
        f'<defs>{defs}</defs><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff"/>{body}</svg>')
    for f, extra in (('pdf', []), ('png', ['--zoom', '2'])):
        subprocess.run(['rsvg-convert', '-f', f, *extra, svg, '-o', svg[:-3] + f], check=True)

def squeeze(intervals, keep, k):
    """Odwzorowanie 1D: skala 1 wewnątrz elementów, odstępy ponad `keep` skracane k razy."""
    iv = []
    for a, b in sorted(intervals):
        if iv and a <= iv[-1][1]: iv[-1][1] = max(iv[-1][1], b)
        else: iv.append([a, b])
    pts = [(iv[0][0], 0.0)]
    for i, (a, b) in enumerate(iv):
        if i:
            g = a - iv[i-1][1]
            pts.append((a, pts[-1][1] + min(g, keep + max(0, g - keep) * k)))
        pts.append((b, pts[-1][1] + b - a))
    def f(v):
        if v <= pts[0][0]: return pts[0][1] + v - pts[0][0]
        for (a, fa), (b, fb) in zip(pts, pts[1:]):
            if v <= b: return fa + (v - a) * (fb - fa) / ((b - a) or 1)
        return pts[-1][1] + v - pts[-1][0]
    return f

# ---------------------------------------------------------------- BPMN
DEFS = '''<marker id="seq" markerWidth="11" markerHeight="10" refX="10" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0L11,5L0,10z"/></marker>
<marker id="msg" markerWidth="15" markerHeight="14" refX="13" refY="7" orient="auto" markerUnits="userSpaceOnUse"><path d="M1,1L13,7L1,13z" fill="#fff" stroke="#000" stroke-width="1.3"/></marker>
<marker id="msg0" markerWidth="10" markerHeight="10" refX="5" refY="5" markerUnits="userSpaceOnUse"><circle cx="5" cy="5" r="4" fill="#fff" stroke="#000" stroke-width="1.3"/></marker>
<marker id="dat" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M1,1L9,5L1,9" fill="none" stroke="#333" stroke-width="1.3"/></marker>'''

def envelope(x, y, filled, w=18, h=12):
    c1, c2 = ('#05629c', '#fff') if filled else ('#fff', '#333')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c1}" stroke="{"#05629c" if filled else "#333"}"/>'
            f'<path d="M{x},{y}l{w/2},{h*.6}l{w/2},{-h*.6}" fill="none" stroke="{c2}" stroke-width="1.3"/>')

def bpmn():
    root = E.parse(os.path.join(P1, 'G07_P1_proces.bpmn')).getroot()
    ids = {e.get('id'): e for e in root.iter() if e.get('id')}
    sub = next(e for e in root.iter() if tag(e) == 'subProcess')
    inner = {e.get('id') for e in sub.iter() if e is not sub}
    shapes, edges = [], []
    for d in root.iter():
        m = ids.get(d.get('bpmnElement'))
        if m is None: continue
        if tag(d) == 'BPMNShape':
            b = next(c for c in d if tag(c) == 'Bounds').attrib
            r = [float(b[k]) for k in ('x', 'y', 'width', 'height')]
            if r[2]: shapes.append((m, r))
        elif tag(d) == 'BPMNEdge':
            edges.append((m, [(float(c.get('x')), float(c.get('y'))) for c in d if tag(c) == 'waypoint']))
    draw(([s for s in shapes if s[0].get('id') not in inner], [e for e in edges if e[0].get('id') not in inner]),
         'G07_P1_rys3_1_BPMN', 16.5, True, ids)
    draw(([s for s in shapes if s[0].get('id') in inner and 'data' not in tag(s[0])], [e for e in edges if e[0].get('id') in inner and tag(e[0]) == 'sequenceFlow']),
         'G07_P1_rys3_2_podproces', 16, False, ids)

# przesunięcie etykiet względem środka elementu: (dx, dy, kotwica)
LBL = {'Plan zatwierdzony?': (0, 40, 'middle'), 'Faktura zgodna?': (-8, 42, 'end'),
       'Dostawa zgodna?': (0, -42, 'middle'), 'Tygodniowy cykl zakupów': (-2, 48, 'middle'),
       'Zamówienie zakupu': (-26, 4, 'end'),
       '3 dni bez potwierdzenia': (-23, 24, 'end'), 'Dostawa otrzymana': (18, 30, 'start')}
MSG = {'Zamówienie': 255, 'Potwierdzenie': 225, 'Ponaglenie': 280, 'Reklamacja': 460, 'Faktura': 520,
       'Płatność': 580, 'Zlecenie transportu': 1070, 'Dostawa': 1070, 'Dostawa zastępcza': 1010}

def draw(model, name, fs, main, ids):
    shapes, edges = model
    flow = [(m, r) for m, r in shapes if tag(m) not in ('participant', 'lane', 'subProcess')]
    fx = squeeze([(r[0], r[0] + r[2]) for _, r in flow], 24, .22 if main else .6)
    fy = (lambda v: v)
    if main:
        fy = squeeze([(8, 58), (150, 600), (690, 890), (940, 1170), (1294, 1344)], 30, .35)
    o, right = [], max(fx(r[0] + r[2]) for _, r in flow) + 60
    left = fx(min(r[0] for _, r in flow)) - 72
    for m, (x, y, w, h) in shapes:
        k = tag(m)
        if k not in ('participant', 'lane'): continue
        Y, H = fy(y), fy(y + h) - fy(y)
        X = left - (34 if k == 'participant' else 0)
        o.append(f'<rect x="{X}" y="{Y}" width="{right - X}" height="{H}" fill="none" stroke="#000" stroke-width="1.2"/>')
        small = k == 'participant' and m.get('name') != 'BikeForge'
        if small:
            o.append(text((left + right) / 2, Y + H / 2, [m.get('name')], 20, style='font-weight="bold"'))
        else:
            cx = X + (17 if k == 'participant' else 21)
            o.append(f'<g transform="translate({cx},{Y + H/2}) rotate(-90)">' +
                     text(0, 0, wrap(m.get('name'), H - 8, fs), fs, style='font-weight="bold"') + '</g>')
    labels, late = [], []
    for m, pts in edges:
        k = tag(m); q = [(fx(a), fy(b)) for a, b in pts]
        if k == 'association' and abs(q[0][0] - q[2 % len(q)][0]) < .1 and len(q) > 4: q = q[2:]
        st = {'sequenceFlow': 'stroke="#000" marker-end="url(#seq)"',
              'messageFlow': 'stroke="#000" stroke-dasharray="8 5" marker-start="url(#msg0)" marker-end="url(#msg)"',
              'association': 'stroke="#333" stroke-dasharray="1.5 4" marker-end="url(#dat)"'}[k]
        (late if k == 'messageFlow' else o).append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in q)}" fill="none" stroke-width="1.4" {st}/>')
        n = m.get('name')
        if k == 'messageFlow':
            a = max(q, key=lambda p: p[1])[0] if n != 'Ponaglenie' else q[-1][0]
            dx, an = {'Dostawa': (9, 'start'), 'Zlecenie transportu': (-9, 'end'), 'Dostawa zastępcza': (-9, 'end')}.get(n, (0, 'middle'))
            labels.append(text(a + dx, fy(MSG[n]), wrap(n, 100, fs), fs, an, 'font-style="italic" ' + HALO))
        elif n:
            (a, b), (c, d) = q[0], q[1]
            labels.append(text((a + c) / 2, b - 10, [n], fs - 2) if b == d else
                          text(a + 8, b + (22 if d > b else -14), [n], fs, 'start', HALO))
    for m, (x, y, w, h) in sorted(shapes, key=lambda s: tag(s[0]) == 'boundaryEvent'):
        k, n = tag(m), m.get('name') or ''
        if k in ('participant', 'lane'): continue
        X, Y = fx(x), fy(y); W, H = fx(x + w) - X, fy(y + h) - Y
        cx, cy = X + W / 2, Y + H / 2
        kids = {tag(c) for c in m}
        if k.lower().endswith('task') or k == 'subProcess':
            o.append(f'<rect x="{X:.1f}" y="{Y:.1f}" width="{W:.1f}" height="{H:.1f}" rx="8" fill="#ecefff" stroke="#05629c" stroke-width="2"/>')
            mi = 'multiInstanceLoopCharacteristics' in kids
            off = 6 if k in ('sendTask', 'receiveTask') else 0
            ls = wrap(n, W - 2, fs); f2 = fs
            if len(ls) > 2 and off: off, mi_off, f2 = -9, 0, fs - 1
            else: mi_off = 5 if mi else 0
            o.append(text(cx, cy + off - mi_off, ls, f2))
            if k in ('sendTask', 'receiveTask'): o.append(envelope(X + 4, Y + 4, k == 'sendTask', 16, 10))
            if mi: o.append(f'<path d="M{cx-5},{Y+H-13}v10m5,-10v10m5,-10v10" stroke="#05629c" stroke-width="2.4"/>')
            if k == 'subProcess':
                o.append(f'<path d="M{cx-8},{Y+H-18}h16v16h-16zM{cx},{Y+H-15}v10M{cx-5},{Y+H-10}h10" fill="none" stroke="#05629c" stroke-width="1.8"/>')
            continue
        if 'Gateway' in k:
            o.append(f'<path d="M{cx},{Y}L{X+W},{cy}L{cx},{Y+H}L{X},{cy}z" fill="#ffffcc" stroke="#a6a61d" stroke-width="1.8"/>')
            a = 9 if k == 'parallelGateway' else 6
            o.append(f'<path d="M{cx-a},{cy}h{2*a}M{cx},{cy-a}v{2*a}" stroke="#77770f" stroke-width="3.5"/>' if a == 9 else
                     f'<path d="M{cx-a},{cy-a}l{2*a},{2*a}M{cx-a},{cy+a}l{2*a},{-2*a}" stroke="#77770f" stroke-width="3"/>')
        elif 'Event' in k:
            r = H / 2
            f, s, sw = {'startEvent': ('#e6ff97', '#62a716', 2), 'endEvent': ('#eeaaaa', '#990000', 4)}.get(k, ('#fffdf0', '#8f8740', 1.8))
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
            if k not in ('startEvent', 'endEvent'): o.append(f'<circle cx="{cx}" cy="{cy}" r="{r-4}" fill="none" stroke="{s}" stroke-width="1.5"/>')
            if 'timerEventDefinition' in kids: o.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="#fff" stroke="#333" stroke-width="1.3"/><path d="M{cx},{cy-6}v6h5" fill="none" stroke="#333" stroke-width="1.4"/>')
            if 'messageEventDefinition' in kids: o.append(envelope(cx - 8, cy - 5.5, False, 16, 11))
        elif k == 'dataObject':
            o.append(f'<path d="M{X},{Y}h{W-11}l11,11v{H-11}h{-W}zM{X+W-11},{Y}v11h11" fill="#f0f0f0" stroke="#444" stroke-width="1.2"/>')
        elif 'dataStore' in k:
            o.append(f'<path d="M{X},{Y+7}a{W/2},7 0 0 1 {W},0v{H-14}a{W/2},7 0 0 1 {-W},0zM{X},{Y+7}a{W/2},7 0 0 0 {W},0M{X},{Y+13}a{W/2},7 0 0 0 {W},0" fill="#f0f0f0" stroke="#444" stroke-width="1.2"/>')
        if n:
            lines = wrap(n, 118 if 'data' in k else 100, fs)
            if 'dataStore' in k and y < 600: LBL_ = (6, -H / 2 - 6 - len(lines) * fs * .56, 'middle')
            else: LBL_ = None
            dx, dy, an = LBL_ or LBL.get(n, (0, H / 2 + 8 + len(lines) * fs * .56, 'middle'))
            labels.append(text(cx + dx, cy + dy, lines, fs, an, HALO))
    o += late + labels
    if main:
        save(name, ''.join(o), left - 36, fy(8) - 2, right - left + 38, fy(1344) - fy(8) + 4, DEFS)
    else:
        ys = [fy(r[1]) for _, r in flow]; ye = [fy(r[1] + r[3]) for _, r in flow]
        save(name, ''.join(o), left + 22, min(ys) - 34, right - left - 44, max(ye) - min(ys) + 102, DEFS)

# ---------------------------------------------------------------- ArchiMate
XT = '{http://www.w3.org/2001/XMLSchema-instance}type'
STEREO = {'Stakeholder': 'interesariusz', 'Driver': 'czynnik', 'Assessment': 'ocena', 'Goal': 'cel', 'Outcome': 'wynik',
          'Principle': 'zasada', 'Requirement': 'wymaganie', 'BusinessRole': 'rola', 'BusinessProcess': 'proces',
          'ApplicationService': 'usługa', 'ApplicationComponent': 'komponent', 'DataObject': 'obiekt danych', 'Node': 'węzeł'}
def color(t):
    if t.startswith('Business'): return '#ffffb5'
    if t.startswith('Application') or t == 'DataObject': return '#b5ffff'
    return '#c9e7b7' if t == 'Node' else '#dcd9ff'
ADEFS = '''<marker id="tri" markerWidth="14" markerHeight="14" refX="12" refY="7" orient="auto" markerUnits="userSpaceOnUse"><path d="M1,1L12,7L1,13z" fill="#fff" stroke="#000"/></marker>
<marker id="open" markerWidth="11" markerHeight="12" refX="10" refY="6" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1,1L10,6L1,11" fill="none" stroke="#000" stroke-width="1.2"/></marker>
<marker id="full" markerWidth="11" markerHeight="10" refX="10" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0L10,5L0,10z"/></marker>
<marker id="ball" markerWidth="8" markerHeight="8" refX="4" refY="4" markerUnits="userSpaceOnUse"><circle cx="4" cy="4" r="3.2"/></marker>'''

def clip(r, p):
    """Punkt na brzegu prostokąta r na odcinku środek(r) → p."""
    cx, cy = r[0] + r[2] / 2, r[1] + r[3] / 2; dx, dy = p[0] - cx, p[1] - cy
    t = min(r[2] / 2 / abs(dx) if dx else math.inf, r[3] / 2 / abs(dy) if dy else math.inf)
    return cx + dx * t, cy + dy * t

def spread(ch, box, el):
    """Rozsuwa końce linii dostępu do danych, żeby groty się nie zlewały."""
    acc = [(c.get('id'), s.get('id'), s.get('target')) for c in ch for s in c.findall('sourceConnection')
           if 'Access' in el[s.get('archimateRelationship')].get(XT)]
    out = {}
    for src, con, dst in acc:
        a, z = box[src], box[dst]
        into = sorted((box[x][0], x) for x, _, d in acc if d == dst)
        f = (into.index((a[0], src)) + 1) / (len(into) + 1)
        zx, zy = z[0] + z[2] * f * .7, z[1] + z[3]
        if z[1] + z[3] > a[1]:
            out[src, con] = (a[0] + a[2], a[1] + a[3] / 2), (z[0], z[1] + z[3] / 2); continue
        outs = sorted((box[d][1], d) for x, _, d in acc if x == src and box[d][1] + box[d][3] <= a[1])
        px = a[0] + a[2] * (.55 + .4 * (outs.index((z[1], dst)) + .5) / len(outs))
        out[src, con] = (px, a[1]), (zx, zy)
    return out

def archimate():
    root = E.parse(os.path.join(P1, 'G07_P1_architektura.archimate')).getroot()
    el = {e.get('id'): e for e in root.iter('element')}
    for view, name, fs, kx in (('Motivation View', 'G07_P1_rys5_1_motywacja', 14, .45),
                               ('Layered View', 'G07_P1_rys5_2_warstwowy', 14, .5)):
        v = next(e for e in el.values() if e.get('name') == view)
        ch = [c for c in v.iter('child') if c.get('archimateElement')]
        raw = {c.get('id'): [float(c.find('bounds').get(k)) for k in ('x', 'y', 'width', 'height')] for c in ch}
        fx = squeeze([(r[0], r[0] + r[2]) for r in raw.values()], 40, kx)
        fy = squeeze([(r[1], r[1] + r[3]) for r in raw.values()], 45, kx)
        box = {i: [fx(x), fy(y), fx(x + w) - fx(x), fy(y + h) - fy(y)] for i, (x, y, w, h) in raw.items()}
        ends = spread(ch, box, el)
        o, boxes, lab = [], [], []
        for c in ch:
            b = box[c.get('id')]; e = el[c.get('archimateElement')]; t = e.get(XT).split(':')[1]
            boxes.append(f'<rect x="{b[0]:.1f}" y="{b[1]:.1f}" width="{b[2]:.1f}" height="{b[3]:.1f}" rx="{8 if t in ("Goal","Driver","Assessment","Outcome","Principle","Requirement","Stakeholder","BusinessProcess","ApplicationService") else 0}" fill="{color(t)}" stroke="#333"/>')
            boxes.append(text(b[0] + b[2] / 2, b[1] + 8, [f'«{STEREO[t]}»'], 13, style='font-style="italic" fill="#333"'))
            boxes.append(text(b[0] + b[2] / 2, b[1] + b[3] / 2 + 7, wrap(e.get('name'), b[2] - 12, fs), fs))
            for s in c.findall('sourceConnection'):
                rel = el[s.get('archimateRelationship')]; k = rel.get(XT).split(':')[1].replace('Relationship', '')
                a, z = box[s.get('source')], box[s.get('target')]
                p = clip(a, (z[0] + z[2] / 2, z[1] + z[3] / 2)); q = clip(z, (a[0] + a[2] / 2, a[1] + a[3] / 2))
                if (c.get('id'), s.get('id')) in ends: p, q = ends[c.get('id'), s.get('id')]
                acc = {'0': 'marker-end="url(#open)"', '1': 'marker-start="url(#open)"', '2': '',
                       '3': 'marker-start="url(#open)" marker-end="url(#open)"'}[rel.get('accessType', '0')]
                st = {'Association': '', 'Influence': 'stroke-dasharray="7 4" marker-end="url(#open)"',
                      'Realization': 'stroke-dasharray="2.5 3" marker-end="url(#tri)"',
                      'Assignment': 'marker-start="url(#ball)" marker-end="url(#full)"',
                      'Serving': 'marker-end="url(#open)"', 'Access': 'stroke-dasharray="1.5 3" ' + acc}[k]
                o.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#000" stroke-width="1.1" {st}/>')
                if rel.get('strength'):
                    lab.append(text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, [rel.get('strength')], 18, style='font-weight="bold" ' + HALO))
        W = max(b[0] + b[2] for b in box.values()); H = max(b[1] + b[3] for b in box.values())
        X = min(b[0] for b in box.values()); Y = min(b[1] for b in box.values())
        save(name, ''.join(o + boxes + lab), X - 3, Y - 3, W - X + 6, H - Y + 6, ADEFS)
        print(name, round(W - X), round(H - Y))

if __name__ == '__main__':
    bpmn(); archimate()
