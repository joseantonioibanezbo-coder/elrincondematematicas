# Guardia de las páginas de la web (29 nov 2026).
# Si un push hace desaparecer de una página .html algo que ya estaba publicado (un vídeo de YouTube,
# un enlace a un PDF o Word, o una marca ✓ del resumen de una unidad), deja esa página como estaba
# justo antes del push. Pasa sobre todo al regenerar la web con un build.py que no está al día.
# La portada (index.html) solo muestra los últimos vídeos, que van rotando: allí solo cuenta si un vídeo
# desaparece de toda la web.
# Para quitar algo a propósito (p. ej. un vídeo mal enlazado), poner [quitar] en el mensaje del commit.
import re, subprocess, sys
def g(*a): return subprocess.run(['git',*a],capture_output=True,text=True,check=True).stdout
antes, ahora = sys.argv[1], sys.argv[2]
if set(antes) == {'0'}: sys.exit(0)
if '[quitar]' in g('log','--format=%B',f'{antes}..{ahora}'): print('Quitar pedido: no toco nada'); sys.exit(0)
YT = re.compile(r'(?:youtu\.be/|youtube\.com/(?:watch\?v=|shorts/|embed/)|ytimg\.com/vi/|\[")([A-Za-z0-9_-]{11})')
DOC = re.compile(r'href="([^"#?]+\.(?:pdf|docx))"')
def cosas(t):
    return set(YT.findall(t)) | {'archivo '+d for d in DOC.findall(t)}, t.count('✓')
restaurados = []
toda = set()
for f in g('ls-tree','-r','--name-only',ahora).split():
    if f.endswith('.html'): toda |= cosas(g('show',f'{ahora}:{f}'))[0]
for linea in g('diff','--name-status',antes,ahora,'--','*.html').splitlines():
    est, f = linea.split('\t')[0], linea.split('\t')[-1]
    if est.startswith('A'): continue  # página nueva: no puede perder nada (9 dic 2026)
    viejo = g('show',f'{antes}:{f}')
    if est.startswith('D'):
        perdido = ['la página entera']
    else:
        (a, ca), (b, cb) = cosas(viejo), cosas(g('show',f'{ahora}:{f}'))
        perdido = sorted((a - b - toda) if f == 'index.html' else (a - b)) + ([f'{ca-cb} marcas ✓'] if cb < ca and f != 'index.html' else [])
    if perdido:
        g('checkout',antes,'--',f)
        restaurados.append(f'{f}: se perdía ' + ', '.join(perdido[:12]) + (' …' if len(perdido) > 12 else ''))
        print('RESTAURADO', restaurados[-1])
open('restaurados_web.txt','w').write('\n'.join(restaurados))
