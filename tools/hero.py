"""Draws assets/hero.svg: a name as a 1 oz copper pour, with a real DC solve on it.

Finite-volume solve of div(sigma grad V) = 0 on the letter shapes, J1 -> J2.
Usage: python hero.py DISPLAY_FONT LABEL_FONT OUT.svg
"""
import sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
import contourpy, matplotlib
from scipy.ndimage import distance_transform_edt, map_coordinates
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import BasePen

W, H = 1200, 600            # px; 10 px = 1 mm
MM = 0.1
AMPS = 10.0
RHO, T = 1.724e-8, 35e-6    # ohm m at 20 C, 1 oz copper
RS = RHO / T
TRACE, PITCH = 8, 15       # each link is a bus of three traces
BAND = 2*PITCH+TRACE
CAP = 162
X0, X1 = 118, 1128

class Poly(BasePen):
    def __init__(s, gs): super().__init__(gs); s.c = []
    def _moveTo(s, p): s.c.append([p])
    def _lineTo(s, p): s.c[-1].append(p)
    def _curveToOne(s, a, b, c):
        p = s.c[-1][-1]
        for t in np.linspace(0, 1, 17)[1:]:
            s.c[-1].append(tuple((1-t)**3*np.array(p)+3*(1-t)**2*t*np.array(a)+3*(1-t)*t*t*np.array(b)+t**3*np.array(c)))
    def _qCurveToOne(s, a, c):
        p = s.c[-1][-1]
        for t in np.linspace(0, 1, 13)[1:]:
            s.c[-1].append(tuple((1-t)**2*np.array(p)+2*(1-t)*t*np.array(a)+t*t*np.array(c)))
    def _closePath(s): pass

class Font:
    def __init__(s, f):
        s.f = TTFont(f); s.gs = s.f.getGlyphSet(); s.cm = s.f.getBestCmap(); s.upm = s.f['head'].unitsPerEm
        s.cap = s.f['OS/2'].sCapHeight or .7*s.upm
    def text(s, t, x, y, size, anchor='start'):
        k = size/s.upm; adv = sum(s.gs[s.cm[ord(c)]].width for c in t)*k
        x -= {'start': 0, 'middle': adv/2, 'end': adv}[anchor]
        pen = SVGPathPen(s.gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        for c in t:
            g = s.gs[s.cm[ord(c)]]; g.draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += g.width*k
        return pen.getCommands()

def raster(contours, scale=4):
    """Signed-area union so counters stay open."""
    im = np.zeros((H*scale, W*scale), np.int16)
    for c in contours:
        a = np.array(c); area = np.sum(a[:, 0]*np.roll(a[:, 1], -1)-a[:, 1]*np.roll(a[:, 0], -1))
        m = Image.new('1', (W*scale, H*scale)); ImageDraw.Draw(m).polygon([(x*scale, y*scale) for x, y in c], fill=1)
        im += np.array(m)*(1 if area > 0 else -1)
    return (im != 0).reshape(H, scale, W, scale).mean((1, 3)) >= .5

def layout(font):
    glyphs, svg = [], []
    for word, top in (('DANIEL', 66), ('ISMAIL', 66+CAP+62)):
        k = CAP/font.cap; boxes = []
        for ch in word:
            p = Poly(font.gs); font.gs[font.cm[ord(ch)]].draw(p)
            pts = np.array([q for c in p.c for q in c]); boxes.append((pts[:, 0].min(), pts[:, 0].max()))
        gap = (X1-X0-sum(b-a for a, b in boxes)*k)/(len(word)-1)
        x = X0
        for ch, (a, b) in zip(word, boxes):
            tr = (k, 0, 0, -k, x-a*k, top+CAP)
            p = Poly(font.gs); font.gs[font.cm[ord(ch)]].draw(TransformPen(p, tr))
            sv = SVGPathPen(font.gs, ntos=lambda v: f'{v:.1f}'); font.gs[font.cm[ord(ch)]].draw(TransformPen(sv, tr))
            glyphs.append((raster(p.c), top)); svg.append(sv.getCommands()); x += (b-a)*k+gap
    return glyphs, svg

def links(glyphs):
    """Bridge neighbouring letters with three traces where the gap is shortest, alternating high/low."""
    out = []
    for r in (0, 6):
        for i in range(5):
            (a, top), (b, _) = glyphs[r+i], glyphs[r+i+1]; best = None
            for y in range(top+6, top+CAP-BAND-5, 2):
                ra = np.array([np.max(np.nonzero(a[j])[0], initial=-1) for j in range(y, y+BAND)])
                lb = np.array([np.min(np.nonzero(b[j])[0], initial=9999) for j in range(y, y+BAND)])
                x0, x1 = ra.min()-3, lb.max()+3
                low = (y-top)/CAP
                cost = (x1-x0) + 34*((1-low) if i % 2 == 0 else low)
                if best is None or cost < best[0]: best = (cost, y, ra, lb)
            _, y, ra, lb = best
            for t in range(3):
                o = t*PITCH; a0, b0 = int(ra[o:o+TRACE].min())-3, int(lb[o:o+TRACE].max())+3
                out.append((a0, y+o, b0-a0, TRACE))
    return out

def solve(mask, src, snk):
    """Unit drop between two equipotential pads; returns V (nan off copper) and conductance in squares."""
    idx = -np.ones(mask.shape, int); idx[mask] = np.arange(mask.sum()); n = mask.sum()
    I, J = [], []
    for a, b in ((idx[:, :-1], idx[:, 1:]), (idx[:-1], idx[1:])):
        k = (a >= 0) & (b >= 0); I.append(a[k]); J.append(b[k])
    I, J = np.concatenate(I), np.concatenate(J)
    L = sp.coo_matrix((np.ones(2*len(I)), (np.r_[I, J], np.r_[J, I])), (n, n)).tocsr()
    A = sp.diags(np.asarray(L.sum(1)).ravel())-L
    v = np.zeros(n); fixed = np.zeros(n, bool)
    v[idx[snk & mask]] = 1; fixed[idx[(src | snk) & mask]] = True; fr = ~fixed
    b = -A[fr][:, fixed]@v[fixed]
    v[fr] = sla.spsolve(A[fr][:, fr].tocsc(), b)
    flow = A@v
    i_in, i_out = -flow[idx[src & mask]].sum(), flow[idx[snk & mask]].sum()
    assert abs(i_in-i_out) < 1e-6*i_in, 'current not conserved'
    V = np.full(mask.shape, np.nan); V[mask] = v
    return V, i_in

def main():
    disp, lab, out = sys.argv[1:4]
    # check against the closed form first: a 600 x 34 strip between end contacts
    m = np.zeros((60, 620), bool); m[10:44, 5:615] = True
    s = np.zeros_like(m); s[:, 5] = True; e = np.zeros_like(m); e[:, 614] = True
    _, g = solve(m, s, e); print(f'strip: {1/g:.4f} squares, closed form {609/34:.4f}')

    font, small = Font(disp), Font(lab)
    glyphs, svg = layout(font)
    rects = links(glyphs)
    t1, t2 = 66, 66+CAP+62
    yA, yB = t1+CAP//2-BAND//2, t2+CAP//2-BAND//2
    PX, R = 58, 25
    rects += [(PX, y+t*PITCH, X0-PX+12, TRACE) for y in (yA, yB) for t in range(3)]
    lx = np.nonzero(glyphs[11][0][t2+4])[0]
    rects += [(int(lx.mean())-BAND//2+t*PITCH, t1+CAP-4, TRACE, 70) for t in range(3)]      # row 1 -> row 2
    mask = np.zeros((H, W), bool)
    for g_, _ in glyphs: mask |= g_
    for x, y, w, h in rects: mask[y:y+h, x:x+w] = True
    yy, xx = np.mgrid[:H, :W]
    c1, c2 = (PX, yA+BAND//2), (PX, yB+BAND//2)
    d1, d2 = ((xx-c[0])**2+(yy-c[1])**2 for c in (c1, c2))
    mask |= (d1 <= R*R) | (d2 <= R*R)
    V, g = solve(mask, d1 <= 16*16, d2 <= 16*16)
    Rtot = RS/g; mv = AMPS*Rtot*1e3
    fine = mask.repeat(2, 0).repeat(2, 1)
    up = lambda q: q.repeat(2, 0).repeat(2, 1)
    _, g2 = solve(fine, up(d1 <= 256), up(d2 <= 256))
    print(f'R = {Rtot*1e3:.2f} mohm, drop = {mv:.1f} mV at {AMPS:g} A; h/2 changes it by {abs(g/g2-1)*100:.2f} %')

    # filled bands, slightly past the copper edge; a mask of the letter outlines trims them
    dist, near = distance_transform_edt(~mask, return_indices=True)
    Ve = V[near[0], near[1]]; Ve = np.where(dist > 5, np.nan, Ve)
    N = 60; lv = np.linspace(0, 1, N+1); lv[0], lv[-1] = -.01, 1.01
    cg = contourpy.contour_generator(xx+.5, yy+.5, np.ma.masked_invalid(Ve), fill_type='OuterOffset')
    cm = matplotlib.colormaps['turbo']; bands = []
    for i in range(N):
        d = ''
        for pts, off in zip(*cg.filled(lv[i], lv[i+1])):
            for a, b in zip(off[:-1], off[1:]):
                q = rdp(pts[a:b], .22)
                if len(q) > 3: d += 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x, y in q)+'Z'
        c = matplotlib.colors.to_hex(cm(.07+.86*(i+.5)/N))
        bands.append(f'<path style="--i:{i}" fill="{c}" stroke="{c}" stroke-width=".8" d="{d}"/>')

    # streamlines of J = -sigma grad V, seeded evenly across the first trace
    Gy, Gx = np.gradient(Ve); Gx, Gy = np.nan_to_num(Gx), np.nan_to_num(Gy); lines = []
    for y0 in [yA+t*PITCH+o for t in range(3) for o in (3., 5.)]:
        p = np.array([y0, 92.]); tr = [p[::-1].copy()]
        def step(q):
            v = np.array([map_coordinates(G, q[:, None], order=1)[0] for G in (Gy, Gx)]); return v/(np.hypot(*v)+1e-30)
        for _ in range(12000):
            k = step(p); p = p+1.0*step(p+.5*k); tr.append(p[::-1].copy())
            if np.hypot(p[1]-c2[0], p[0]-c2[1]) < 20: break
        else: print('streamline did not reach J2', y0); continue
        lines.append(rdp(np.array(tr)+.5, .25))
    print(len(lines), 'streamlines')
    flow = ''.join(f'<path style="--d:{-((j*37)%90)/10:.1f}s" d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in l)}"/>' for j, l in enumerate(lines))

    clip = ''.join(f'<path d="{d}"/>' for d in svg)+''.join(f'<path d="M{x} {y}v{h}h{w}v{-h}z"/>' for x, y, w, h in rects)
    clip += ''.join(f'<path d="M{c[0]+R} {c[1]}a{R} {R} 0 1 0 {-2*R} 0a{R} {R} 0 1 0 {2*R} 0z"/>' for c in (c1, c2))
    bw, by = 370, 556; bx = X1-bw
    bar = ''.join(f'<rect x="{bx+bw*i/N:.1f}" y="{by}" width="{bw/N+.6:.1f}" height="10" fill="{matplotlib.colors.to_hex(cm(.07+.86*(i+.5)/N))}"/>' for i in range(N))
    t = lambda s_, x, y, z, a='start', o=1: f'<path opacity="{o}" d="{small.text(s_, x, y, z, a)}"/>'
    labels = t('Hardware engineer', 40, 534, 34)
    labels += t('PCB design, embedded firmware, signal and power integrity', 40, 567, 21, o=.8)
    labels += t('0', bx, by-11, 18, o=.8)+t('10 A through 1 oz copper', bx+bw/2-16, by-11, 18, 'middle', .8)+t(f'{mv:.0f} mV', X1, by-11, 18, 'end', .8)
    labels += t('J1', PX, c1[1]-R-12, 18, 'middle', .8)+t('J2', PX, c2[1]+R+25, 18, 'middle', .8)
    pads = ''.join(f'<circle cx="{c[0]}" cy="{c[1]}" r="16" fill="#E9C46A"/><circle cx="{c[0]}" cy="{c[1]}" r="8.5" fill="#04122B"/>' for c in (c1, c2))
    open(out, 'w').write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Daniel Ismail, hardware engineer</title>
<desc id="d">The name Daniel Ismail drawn as a copper pour and coloured by voltage drop as 10 A flows from J1 to J2. Total drop {mv:.0f} millivolts.</desc>
<style>
.b path{{animation:on .5s both;animation-delay:calc(var(--i)*40ms + .3s)}}
.f path{{fill:none;stroke:#fff;stroke-width:2.6;stroke-linecap:round;stroke-dasharray:9 81;animation:go 3.2s linear infinite;animation-delay:var(--d)}}
.f{{animation:on 1s 2.9s both}}
@keyframes on{{from{{opacity:0}}}}
@keyframes go{{to{{stroke-dashoffset:-90}}}}
@media (prefers-reduced-motion:reduce){{.b path,.f,.f path{{animation:none}}}}
</style>
<defs><mask id="c" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><g fill="#fff">{clip}</g></mask></defs>
<rect width="{W}" height="{H}" rx="14" fill="#04122B"/>
<g mask="url(#c)"><rect width="{W}" height="{H}" fill="#7A4526"/><g class="b">{''.join(bands)}</g></g>
<g class="f">{flow}</g>
{pads}{bar}<g fill="#E6EEFA">{labels}</g>
</svg>''')

def rdp(p, eps):
    """Drop points that sit within eps of the line through their neighbours."""
    keep = np.zeros(len(p), bool); keep[[0, -1]] = True; st = [(0, len(p)-1)]
    while st:
        a, b = st.pop()
        if b-a < 2: continue
        s, d = p[a+1:b]-p[a], p[b]-p[a]; n = np.hypot(*d)
        e = np.abs(s[:, 0]*d[1]-s[:, 1]*d[0])/n if n > 1e-9 else np.hypot(*s.T)
        i = int(e.argmax())
        if e[i] > eps: keep[a+1+i] = True; st += [(a, a+1+i), (a+1+i, b)]
    return p[keep]

if __name__ == '__main__':
    main()
