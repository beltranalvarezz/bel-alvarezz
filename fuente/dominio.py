"""dominio.py: pasa la web a un dominio propio. python fuente/dominio.py midominio.com
Usarlo solo cuando el dominio esté comprado y apuntando a GitHub: desde ese momento la dirección github.io lleva al dominio."""
import sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; d = sys.argv[1].strip().lower(); assert '.' in d and '/' not in d, 'Escribe solo el dominio, por ejemplo midominio.com'
VIEJA = 'https://beltranalvarezz.github.io/bel-alvarezz/'
for n in ('index.html', 'robots.txt', 'sitemap.xml', '404.html'):
    p = R/n; s = p.read_text(encoding='utf-8').replace(VIEJA, f'https://{d}/').replace('"/bel-alvarezz/', '"/'); p.write_text(s, encoding='utf-8', newline='\n')
(R/'CNAME').write_text(d+'\n', encoding='utf-8', newline='\n'); print('Listo para', d)
