"""letras.py: hace las dos letras propias de la web. python letras.py
 «Bel Corte»: letra gorda inclinada, cortada en planos como los personajes de papel. Sale de Barlow Condensed (licencia OFL, que permite cambiarla con otro nombre).
 «Bel Tag»: letra de rotulador de calle, trazada a mano aquí abajo, trazo a trazo."""
import sys, os, math, types, subprocess as sp, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from skimage.measure import find_contours, approximate_polygon
def _nodo(js, d): return sp.run(['node', '-e', f"const z=require('zlib'),b=[];process.stdin.on('data',c=>b.push(c)).on('end',()=>process.stdout.write({js}))"], input=bytes(d), stdout=sp.PIPE, check=True).stdout
if True:                                                                          # brotli con el de node, para no instalar nada
    m = types.ModuleType('brotli'); m.MODE_FONT = 2; m.error = Exception; m.decompress = lambda d: _nodo('z.brotliDecompressSync(Buffer.concat(b))', d); m.compress = lambda d, mode=2, **k: _nodo('z.brotliCompressSync(Buffer.concat(b),{params:{[z.constants.BROTLI_PARAM_MODE]:2,[z.constants.BROTLI_PARAM_QUALITY]:11}})', d); sys.modules['brotli'] = m
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
A = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(A, '..', 'media', 'letras')
CAR = [chr(c) for c in range(32, 127)]+list('áéíóúüñÁÉÍÓÚÜÑ¿¡«»·–…€')
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1]))/2
def glifo(cs):
    p = TTGlyphPen(None)
    for c in cs:
        c = [(round(x), round(y)) for x, y in c]; p.moveTo(c[0]); [p.lineTo(q) for q in c[1:]]; p.closePath()
    return p.glyph()
def guarda(nom, G, ancho, upm, sube, baja, kern=None):
    o = ['.notdef']+[f'u{ord(c):04X}' for c in G]; f = FontBuilder(upm, isTTF=True); f.setupGlyphOrder(o); f.setupCharacterMap({ord(c): f'u{ord(c):04X}' for c in G}); gl = {'.notdef': glifo([])}; gl.update({f'u{ord(c):04X}': glifo(q) for c, q in G.items()}); f.setupGlyf(gl)
    f.setupHorizontalMetrics({n: ((ancho[chr(int(n[1:], 16))] if n != '.notdef' else upm//2), getattr(gl[n], 'xMin', 0) or 0) for n in o}); f.setupHorizontalHeader(ascent=sube, descent=-baja); f.setupNameTable({'familyName': nom, 'styleName': 'Regular', 'licenseDescription': 'SIL Open Font License 1.1'}); f.setupOS2(sTypoAscender=sube, sTypoDescender=-baja, usWinAscent=sube, usWinDescent=baja, sTypoLineGap=0); f.setupPost()
    if kern: f.addOpenTypeFeatures('feature kern {\n'+'\n'.join(f'pos u{ord(a):04X} u{ord(b):04X} {k};' for (a, b), k in kern.items())+'\n} kern;')
    n = os.path.join(D, nom.lower().replace(' ', '-')); f.font.flavor = 'woff2'; f.save(n+'.woff2'); f.font.flavor = None; f.save(os.path.join(A, os.path.basename(n)+'.ttf')); print(nom, len(G), os.path.getsize(n+'.woff2')//1024, 'KB')
# ---------- Bel Corte
def corte():
    F = TTFont(os.path.join(A, 'barlow-condensed-800.woff2')); gs = F.getGlyphSet(); cm = F.getBestCmap(); upm = F['head'].unitsPerEm; k = 1000/upm; G, an = {}, {}
    for c in CAR:
        if ord(c) not in cm: print('falta', c); continue
        r = DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(r); cs = []; P = []
        for op, a in r.value:
            if op == 'moveTo': P = [a[0]]
            elif op == 'lineTo': P.append(a[0])
            elif op == 'qCurveTo':
                q = [P[-1]]+list(a)
                for i in range(1, len(q)-1):
                    p0 = P[-1]; c1 = q[i]; p1 = q[i+1] if i == len(q)-2 else ((q[i][0]+q[i+1][0])/2, (q[i][1]+q[i+1][1])/2); P += [tuple((1-t)**2*np.array(p0)+2*t*(1-t)*np.array(c1)+t*t*np.array(p1)) for t in (.25, .5, .75, 1)]
            elif op == 'curveTo': p0 = np.array(P[-1]); b, c_, d = map(np.array, a); P += [tuple((1-t)**3*p0+3*t*(1-t)**2*b+3*t*t*(1-t)*c_+t**3*d) for t in np.linspace(.125, 1, 8)]
            elif op == 'closePath': cs.append(P)
        o = []
        for p in cs:
            q = np.array(p, float)*k; q = q[np.r_[True, np.hypot(*(q[1:]-q[:-1]).T) > .5]]; q = q[:-1] if np.hypot(*(q[0]-q[-1])) < 1 else q; alto = np.ptp(q[:, 1]); s = int(np.argmax(q[:, 0]+q[:, 1])); q = np.roll(q, -s, 0); q = approximate_polygon(np.vstack([q, q[:1]]), 13 if alto > 200 else 7)[:-1]
            ext = area([tuple(x) for x in q]) < 0; n = len(q); u = []
            for i in range(n):                                                    # esquinas de fuera cortadas a tijera: solo arriba-izquierda y abajo-derecha
                a, b, d = q[i-1], q[i], q[(i+1) % n]; v, w = a-b, d-b; lv, lw = np.hypot(*v), np.hypot(*w); cr = v[0]*w[1]-v[1]*w[0]; co = (v@w)/(lv*lw+1e-9); dia = (b-q.mean(0))@np.array([-1, 1.]); gira = cr > 0 if ext else cr < 0
                if ext and abs(co) < .35 and min(lv, lw) > 85 and gira and abs(dia) > .42*alto: t = 46; u += [b+v/lv*t*(.62 if abs(v[0]) > abs(v[1]) else 1), b+w/lw*t*(.62 if abs(w[0]) > abs(w[1]) else 1)]
                else: u.append(b)
            q = np.array(u); q[:, 0] = q[:, 0]*1.05+q[:, 1]*.13; o.append([tuple(x) for x in q])
        G[c] = o; an[c] = round(F['hmtx'][cm[ord(c)]][0]*k*1.05)+2
    guarda('Bel Corte', G, an, 1000, 1000, 200)
# ---------- Bel Tag: cada letra son sus trazos (x, y), con y=1 arriba
O = [(.36, 1.), (.08, .70), (.08, .20), (.32, -.01), (.60, .26), (.60, .76), (.38, 1.02), (.22, .92)]; P_ = [[(.12, .98), (.10, .5), (.04, -.12)], [(-.06, .88), (.26, 1.05), (.58, .88), (.46, .56), (.10, .42)]]
T = {'A': [[(-.04, -.06), (.18, .50), (.36, 1.06)], [(.36, 1.06), (.50, .50), (.64, -.08)], [(-.10, .28), (.30, .36), (.78, .34)]], 'B': [[(.12, 1.), (.10, .5), (.06, -.02)], [(-.06, .92), (.30, 1.04), (.50, .82), (.36, .60), (.14, .54)], [(.14, .54), (.50, .50), (.62, .24), (.38, .0), (-.06, .02)]],
 'C': [[(.62, .84), (.46, 1.02), (.18, .88), (.05, .46), (.18, .06), (.42, .0), (.70, .18)]], 'D': [[(.14, .98), (.12, .5), (.08, .02)], [(-.08, .90), (.26, 1.02), (.60, .78), (.62, .34), (.36, .02), (-.04, .0)]], 'E': [[(.60, .88), (.38, 1.03), (.14, .86), (.18, .64), (.42, .56)], [(.42, .56), (.12, .46), (.04, .18), (.24, -.02), (.66, .12)]],
 'F': [[(.16, 1.), (.14, .5), (.06, -.12)], [(-.08, .92), (.30, .98), (.68, 1.06)], [(.02, .50), (.26, .54), (.50, .60)]], 'G': [[(.62, .84), (.44, 1.03), (.16, .86), (.05, .44), (.18, .06), (.42, -.02), (.62, .20), (.60, .44)], [(.30, .42), (.50, .46), (.80, .46)]], 'H': [[(.12, 1.02), (.12, .5), (.06, -.04)], [(.62, 1.08), (.60, .5), (.54, -.10)], [(-.08, .42), (.30, .52), (.78, .56)]],
 'I': [[(.14, 1.02), (.13, .5), (.08, -.04)]], 'J': [[(.48, 1.), (.50, .5), (.40, .08), (.18, -.06), (-.02, .16)], [(.14, .96), (.40, 1.0), (.74, 1.04)]], 'K': [[(.12, 1.02), (.12, .5), (.06, -.04)], [(.64, 1.06), (.36, .74), (.12, .46)], [(.12, .46), (.40, .24), (.74, -.12)]], 'L': [[(.16, 1.04), (.12, .5), (.06, .02)], [(.06, .02), (.34, -.02), (.72, .10)]],
 'M': [[(.02, -.06), (.08, .5), (.16, 1.02)], [(.16, 1.02), (.30, .66), (.42, .30)], [(.42, .30), (.58, .70), (.78, 1.06)], [(.78, 1.06), (.80, .5), (.80, -.08)]], 'N': [[(.04, -.06), (.08, .5), (.12, 1.02)], [(.12, 1.02), (.34, .48), (.56, -.02)], [(.56, -.02), (.60, .5), (.68, 1.10)]], 'O': [O], 'P': P_, 'Q': [O, [(.34, .28), (.52, .06), (.80, -.12)]], 'R': P_+[[(.22, .46), (.44, .22), (.76, -.10)]],
 'S': [[(.60, .86), (.40, 1.03), (.14, .88), (.16, .64), (.42, .50), (.58, .28), (.42, .02), (.18, -.02), (-.06, .14)]], 'T': [[(-.10, .88), (.30, .98), (.76, 1.04)], [(.34, .98), (.32, .5), (.26, -.10)]], 'U': [[(.08, 1.02), (.06, .50), (.12, .10), (.32, -.02), (.54, .14), (.62, .56), (.64, 1.06)]], 'V': [[(.0, 1.02), (.12, .5), (.28, -.06)], [(.28, -.06), (.48, .5), (.72, 1.12)]],
 'W': [[(-.02, 1.02), (.06, .5), (.18, -.04)], [(.18, -.04), (.32, .32), (.42, .66)], [(.42, .66), (.52, .32), (.62, -.04)], [(.62, -.04), (.80, .5), (.98, 1.10)]], 'X': [[(.0, 1.0), (.30, .5), (.66, -.06)], [(.64, 1.06), (.32, .5), (-.08, -.08)]], 'Y': [[(.0, 1.02), (.14, .76), (.32, .52)], [(.68, 1.10), (.42, .5), (.12, -.14)]], 'Z': [[(-.04, .90), (.28, .96), (.62, .98)], [(.62, .98), (.34, .52), (.02, .04)], [(.02, .04), (.34, .0), (.76, .10)]],
 '0': [O, ], '1': [[(-.02, .76), (.12, .88), (.26, 1.04)], [(.26, 1.04), (.24, .5), (.18, -.06)]], '2': [[(.02, .80), (.24, 1.03), (.54, .90), (.50, .60), (.24, .28), (.0, .02)], [(.0, .02), (.32, .0), (.70, .08)]], '3': [[(.02, .92), (.32, 1.03), (.54, .84), (.42, .62), (.20, .54)], [(.20, .54), (.52, .48), (.60, .22), (.36, -.02), (-.04, .08)]], '4': [[(.36, 1.02), (.18, .66), (-.02, .34)], [(-.02, .34), (.34, .36), (.74, .42)], [(.50, .72), (.48, .3), (.42, -.12)]],
 '5': [[(.62, 1.04), (.36, 1.0), (.12, .96)], [(.12, .96), (.10, .76), (.08, .56)], [(.08, .56), (.40, .64), (.60, .40), (.44, .06), (.18, -.02), (-.06, .10)]], '6': [[(.52, 1.04), (.24, .80), (.06, .38), (.18, .02), (.44, .0), (.58, .26), (.40, .50), (.10, .36)]], '7': [[(-.04, .92), (.28, .98), (.62, 1.0)], [(.62, 1.0), (.38, .5), (.16, -.12)], [(.12, .46), (.36, .52), (.62, .56)]], '8': [[(.52, .88), (.30, 1.03), (.10, .84), (.28, .60), (.54, .34), (.40, .0), (.12, .04), (.06, .28), (.34, .58), (.56, .82), (.44, 1.0)]], '9': [[(.56, .80), (.36, 1.03), (.08, .84), (.14, .52), (.42, .54), (.58, .84), (.52, .40), (.26, -.10)]],
 '?': [[(.02, .80), (.22, 1.04), (.52, .90), (.48, .64), (.26, .48), (.24, .30)], [(.20, .02), (.23, .0)]], '!': [[(.20, 1.08), (.18, .7), (.12, .30)], [(.08, .02), (.11, .0)]], '.': [[(.06, .02), (.09, .0)]], ',': [[(.12, .06), (.08, -.08), (.0, -.20)]], '-': [[(.0, .44), (.2, .48), (.44, .50)]], ':': [[(.10, .60), (.13, .58)], [(.06, .06), (.09, .04)]], '+': [[(.30, .78), (.28, .5), (.26, .16)], [(.0, .44), (.28, .48), (.60, .52)]], "'": [[(.12, 1.08), (.08, .92), (.04, .80)]]}
G180 = lambda q, w: [[(w-x, .92-y) for x, y in s] for s in q]; T['¿'] = G180(T['?'], .56); T['¡'] = G180(T['!'], .24)
for a, b in zip('ÁÉÍÓÚ', 'AEIOU'): x = {'I': .14}.get(b, .36); T[a] = T[b]+[[(x+.20, 1.44), (x+.10, 1.33), (x-.02, 1.22)]]
T['Ñ'] = T['N']+[[(.10, 1.22), (.26, 1.32), (.42, 1.24), (.62, 1.36)]]; T['Ü'] = T['U']+[[(.18, 1.26), (.21, 1.25)], [(.46, 1.28), (.49, 1.27)]]
def suave(P, n=60):
    P = np.array(P, float); m = len(P); t = np.r_[0, np.cumsum(np.hypot(*(P[1:]-P[:-1]).T)**.6)]; u = np.linspace(0, t[-1], n*m)
    if m == 2: return np.stack([np.interp(u, t, P[:, i]) for i in (0, 1)], 1)
    d = np.gradient(P, t, axis=0); k = np.clip(np.searchsorted(t, u, 'right')-1, 0, m-2); h = (t[k+1]-t[k])[:, None]; s = ((u-t[k])[:, None])/h; return (2*s**3-3*s**2+1)*P[k]+(s**3-2*s**2+s)*h*d[k]+(-2*s**3+3*s**2)*P[k+1]+(s**3-s**2)*h*d[k+1]
def tag():
    K = 420; mx, my = 230, 300; r = np.random.default_rng(7); G, an = {' ': []}, {' ': 330}
    for c, tr in T.items():
        im = Image.new('L', (K+2*mx+200, round(K*1.5)+2*my), 0); d = ImageDraw.Draw(im); yb = im.height-my
        for s in tr:
            q = suave(s); n = len(q); L = np.r_[0, np.cumsum(np.hypot(*(q[1:]-q[:-1]).T))]; f = L/L[-1]
            for (x, y), t in zip(q, f):                                           # punta biselada: cuadrada, inclinada 38°, aprieta al empezar y suelta al final
                g = K*.082*(1.08-.30*t+.05*math.sin(t*9+n)); h = g*.44; X, Y = mx+x*K+y*K*.10, yb-y*K; a = math.radians(-38); ca, sa = math.cos(a), math.sin(a); d.polygon([(X+u*ca-v*sa, Y+u*sa+v*ca) for u, v in ((-g, -h), (g, -h), (g, h), (-g, h))], fill=255)
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(3.2)), float)/255; gr = np.asarray(Image.fromarray((r.random((im.height//5+1, im.width//5+1))*255).astype(np.uint8)).resize(im.size, Image.BICUBIC), float)/255; m = m+(gr-.5)*.20; e = 1000/K*.62; cs = []
        for q in find_contours(m, .5):
            if len(q) < 30: continue
            q = approximate_polygon(q, .9)[:-1]; p = [((x-mx)*e, (yb-y)*e) for y, x in q]
            if abs(area(p)) > 120: cs.append(p)
        x0 = min(x for p in cs for x, _ in p); x1 = max(x for p in cs for x, _ in p); G[c] = [[(x-x0+8, y) for x, y in p] for p in cs]; an[c] = round(x1-x0-6)
    for a in 'abcdefghijklmnopqrstuvwxyzáéíóúñü': G[a] = G[a.upper()]; an[a] = an[a.upper()]
    kern = {(a, b): v for x, y, v in (('LlTtFfPp', 'AaÁá', -60), ('AaÁáLl', 'TtVvYy', -70), ('VvYy', 'AaÁáOoÓó', -60), ('TtFf', 'OoÓóEeÉé', -40), ('RrKk', 'OoTtVvYy', -30)) for a in x for b in y}
    guarda('Bel Tag', G, an, 1000, 1000, 200, kern)
corte(); tag()
