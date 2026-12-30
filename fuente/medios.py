"""medios.py: saca de los vídeos terminados todo lo que usa la web. python medios.py [layal.mp4] [borrador.mp4]"""
import os, sys, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(A); L = os.path.dirname(W); I, V = os.path.join(W, 'media', 'img'), os.path.join(W, 'media', 'video')
V1 = os.path.join(L, 'Vídeo 01 - solo a cenar', 'Vídeo 01 - solo a cenar (FINAL, con voces).mp4'); D3 = os.path.join(L, 'Vídeo 03 - Diamonds Theft (LAYAL)')
V3 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D3, 'Vídeo 03 - Diamonds Theft (FINAL).mp4'); B3 = os.path.join(D3, 'Vídeo 03 - Diamonds Theft (borrador rápido).mp4')
ff = lambda *a: sp.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def foto(v, t, n, w=1600, q=80):
    f = os.path.join(I, n+'.png'); ff('-ss', str(t), '-i', v, '-frames:v', '1', f); im = Image.open(f).convert('RGB'); im = im.resize((w, round(w*im.height/im.width)), Image.LANCZOS); im.save(os.path.join(I, n+'.webp'), quality=q, method=6)
    if w > 1000: im.resize((800, round(800*im.height/im.width)), Image.LANCZOS).save(os.path.join(I, n+'-800.webp'), quality=q-4, method=6)
    os.remove(f)
def bucle(partes, n, w=1280, crf=28):
    e = []; [e.extend(['-ss', str(a), '-t', str(d), '-i', v]) for v, a, d in partes]; k = len(partes); fl = ''.join(f'[{i}:v]scale={w}:-2,fps=24,setsar=1,format=yuv420p[a{i}];' for i in range(k))+''.join(f'[a{i}]' for i in range(k))+f'concat=n={k}:v=1:a=0[o]'
    ff(*e, '-filter_complex', fl, '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow', '-threads', '4', '-movflags', '+faststart', os.path.join(V, n+'.mp4'))
T = [lambda: bucle([(V1, 24.85, 2.3), (V3, 15.40, 1.75), (V1, 33.95, 1.9), (V3, 19.9, 2.4), (V1, 41.4, 2.6), (V3, 8.7, 2.3)], 'portada', 1600, 27), lambda: bucle([(V3, .5, 1.5), (V3, 11.3, 1.4), (V3, 13., 2.2), (V3, 23.4, 1.6), (V3, 26.3, 1.6), (V3, 29.7, 2.2)], 'layal-bucle', 1280, 27)]
T += [lambda a=a: foto(*a) for a in ((V1, 25.9, 'coche'), (V1, 19., 'loft'), (V1, 32.6, 'calle'), (V1, 35.1, 'grito'), (V1, 37.4, 'kebab'), (V1, 42.2, 'quedada'), (V1, 12.4, 'llamada'), (V1, 44.9, 'frente'), (V1, 26.6, 'portada'), (V3, 1.3, 'layal-tienda'), (V3, 15.0, 'layal-cruce'), (V3, 24.4, 'layal-pared'), (V3, 26.9, 'layal-maletero'), (V3, 30.6, 'layal-andando'), (V3, 42., 'layal-final'), (V3, 21.5, 'layal-callejon'), (B3, 30.6, 'antes'), (V3, 30.6, 'despues'))]
with ThreadPoolExecutor(4) as p: [f.result() for f in [p.submit(t) for t in T]]
m = Image.open(os.path.join(L, 'Firma', 'fuente', 'firma_mascara.png')).convert('RGB').getchannel(0); m = m.crop(m.getbbox()); m = m.resize((640, round(640*m.height/m.width)), Image.LANCZOS); f = Image.new('RGBA', m.size, (244, 239, 230, 0)); f.putalpha(m); f.save(os.path.join(I, 'firma.webp'), quality=90)
print(m.size, {x: os.path.getsize(os.path.join(V, x))//1024 for x in os.listdir(V)})
