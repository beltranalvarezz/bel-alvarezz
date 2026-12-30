"""pieza.py: pinta el grafiti «168» de la web (media/img/pieza-168.webp) y las gotas de espray. python pieza.py [texto]"""
import os, sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
A = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(A, '..', 'media', 'img'); TX = sys.argv[1] if len(sys.argv) > 1 else '168'; r = random.Random(11); W, H = 2500, 1240
B = lambda m, n: m.filter(ImageFilter.GaussianBlur(n)); crece = lambda m, n: B(m, n).point(lambda v: max(0, min(255, int((v-22)*7)))); im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
def capa(c, m): im.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), v) for v in c]+[m]))
def letra(c, giro, sx, sy, inc, x, y):
    f = ImageFont.truetype(os.path.join(A, 'bel-corte.ttf'), 960); m = Image.new('L', (1400, 1400), 0); d = ImageDraw.Draw(m); d.text((700, 700), c, font=f, fill=255, anchor='mm', stroke_width=(26 if c == '1' else 4), stroke_fill=255)
    m = B(m, 9).point(lambda v: max(0, min(255, (v-104)*6))); m = m.transform(m.size, Image.AFFINE, (1/sx, inc, 700-700/sx-700*inc, 0, 1/sy, 700-700/sy), Image.BICUBIC).rotate(giro, Image.BICUBIC); z = Image.new('L', (W, H), 0); z.paste(m, (int(x-700), int(y-700))); return z
n = len(TX); paso = 610; x0 = W/2-paso*(n-1)/2; M = [letra(c, (7, -5, 6, -4)[k % 4], 1.34, (1.02, .94, 1.04, .96)[k % 4], (.06, -.02, .04, 0)[k % 4], x0+paso*k+(70 if k == 0 else 0), H/2+(-30, 26, -22, 20)[k % 4]) for k, c in enumerate(TX)]
todo = M[0]
for m in M[1:]: todo = ImageChops.lighter(todo, m)
nu = Image.new('L', (W, H), 0); d = ImageDraw.Draw(nu)
for k in range(19): x = 330+k*102; y = H/2+150*math.sin(k*1.25+.6); R = r.randint(200, 285); d.ellipse((x-R, y-R*.88, x+R, y+R*.88), fill=255)
g = np.random.default_rng(3).random((H, W)); bo = np.asarray(B(nu, 60), float)/255; capa((15, 128, 126), Image.fromarray((np.clip((bo*2.2-.45-g*.75), 0, 1)*255).astype(np.uint8)))
capa((244, 239, 230), crece(todo, 30)); so = crece(todo, 15); S_ = so
for k in range(1, 15): S_ = ImageChops.lighter(S_, ImageChops.offset(so, -3*k, 3*k))
capa((14, 9, 11), S_); yy = np.linspace(0, 1, H)[:, None]*np.ones((1, W)); xx = np.linspace(0, 1, W)[None]*np.ones((H, 1)); q = np.clip((yy-.2)/.6+.07*np.sin(xx*21), 0, 1)[..., None]; a, b, c = (np.array(v, float) for v in ((255, 214, 120), (255, 96, 58), (178, 32, 24))); de = np.where(q < .5, a+(b-a)*q*2, b+(c-b)*(q*2-1)).astype(np.uint8)
for m in M:
    capa((14, 9, 11), crece(m, 10)); im.alpha_composite(Image.merge('RGBA', [*Image.fromarray(de).split(), m])); br = ImageChops.subtract(m, ImageChops.offset(m, 13, 15)); capa((255, 247, 226), B(br, 1.4).point(lambda v: int(v*.9))); os_ = ImageChops.subtract(m, ImageChops.offset(m, -16, -18)); capa((112, 14, 18), B(os_, 1.4).point(lambda v: int(v*.55)))
    ma = np.asarray(m) > 200; t = Image.new('L', (W, H), 0); dt = ImageDraw.Draw(t)
    for y in range(int(H*.52), H, 24):
        R = 2+7*(y/H-.5)
        for x in range((y//24 % 2)*12, W, 24):
            if ma[y, x]: dt.ellipse((x-R, y-R, x+R, y+R), fill=120)
    capa((255, 196, 120), ImageChops.multiply(t, m))
d = ImageDraw.Draw(im); tm = np.asarray(S_)
for _ in range(16):
    x = r.randint(330, W-360); s = np.nonzero(tm[:, x] > 120)[0]
    if len(s): y = int(s[-1])-6; l = r.randint(40, 190); w = r.choice((5, 6, 8)); y1 = min(H-10, y+l); co = r.choice(((14, 9, 11, 255), (14, 9, 11, 255), (226, 66, 36, 255))); d.rounded_rectangle((x-w, y, x+w, y1), w, fill=co); d.ellipse((x-w*1.5, y1-w*2.6, x+w*1.5, y1+w*.7), fill=co)
for _ in range(150): x, y, R = r.gauss(W/2, W*.25), r.gauss(H/2, H*.26), abs(r.gauss(0, 3.4))+1.3; d.ellipse((x-R, y-R, x+R, y+R), fill=r.choice(((244, 239, 230, 235), (15, 150, 146, 235), (255, 96, 58, 235))))
bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop(bb); im = im.resize((1500, round(1500*im.height/im.width)), Image.LANCZOS); im.save(os.path.join(I, 'pieza-168.webp'), quality=88, method=6); print(im.size, os.path.getsize(os.path.join(I, 'pieza-168.webp'))//1024, 'KB')
