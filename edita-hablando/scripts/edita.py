#!/usr/bin/env python3
"""edita-hablando · un comando por paso.
  python edita.py comprobar | instalar
  python edita.py mira   <proyecto> <vídeo> [--idioma es]     palabras con su segundo y propuesta de cortes
  python edita.py corta  <proyecto> ["oído=correcto" …]       aplica trabajo/cortes.json y corrige palabras
  python edita.py recorta <proyecto>                          te separa del fondo
  python edita.py portadas <proyecto> <carpeta>               saca img/p1.jpg… de tus vídeos o fotos
  python edita.py caras  <proyecto>                           hoja de caras para elegir el primer fotograma
  python edita.py hoja   <proyecto> [1.2,3.4,…]               imagen con los momentos clave + comprobaciones
  python edita.py ver    <proyecto>                           vista previa en el navegador
  python edita.py video  <proyecto> [--fino] [--musica ritmo|suave|sin|archivo] [--trozo 6,10.5]
"""
import argparse, os, platform, shutil, subprocess, sys, webbrowser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
AQUI = os.path.dirname(os.path.abspath(__file__)); ENV = os.path.join(CASA, 'python'); PY = os.path.join(ENV, 'Scripts', 'python.exe') if os.name == 'nt' else os.path.join(ENV, 'bin', 'python')
MODELO = dict(nombre='rvm_resnet50_fp32.torchscript', url='https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.torchscript', sha='072adec3c75a1af773ec35d8b595612f8e3472b7a4b8a210684432b493376852', mb=103)
PIP = ['numpy>=1.26,<3', 'opencv-python-headless>=4.9,<6', 'torch>=2.4,<2.13', 'faster-whisper>=1.1,<2']   # torch 2.13 y posteriores ya no abren el modelo de recorte

# ── equipo ──
def estado():
    def hay(c): return shutil.which(c) is not None
    def mod(m): return os.path.exists(PY) and subprocess.run([PY, '-c', f'import {m}' + ('; torch.jit.load' if m == 'torch' else '')], capture_output=True).returncode == 0
    node = hay('node') and int((subprocess.run(['node', '-v'], capture_output=True, text=True).stdout.strip().lstrip('v') or '0').split('.')[0]) >= 18
    chrome = any(os.path.exists(x) for x in ('/Applications/Google Chrome.app', r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe', '/usr/bin/google-chrome', '/opt/google/chrome/chrome'))
    return [('Python 3.10 o más', sys.version_info >= (3, 10), 'https://www.python.org/downloads/'), ('ffmpeg', hay('ffmpeg') and hay('ffprobe'), 'Mac: brew install ffmpeg · Windows: winget install Gyan.FFmpeg'), ('Node 18 o más', node, 'Mac: brew install node · Windows: winget install OpenJS.NodeJS.LTS'),
            ('Google Chrome', chrome, 'https://www.google.com/chrome/'), ('piezas de Python', all(mod(m) for m in ('numpy', 'cv2', 'torch', 'faster_whisper')), 'instalar'), ('piezas de Node', os.path.isdir(os.path.join(AQUI, 'node_modules', 'playwright-core')), 'instalar'), ('modelo de recorte', os.path.exists(os.path.join(CASA, 'modelos', MODELO['nombre'])), 'instalar')]
def comprobar():
    e = estado(); [print(f"  {'✓' if ok else '✗'} {n}" + ('' if ok else f'  → {"lo pone «edita.py instalar»" if c == "instalar" else c}')) for n, ok, c in e]; ok = all(x[1] for x in e); print('✓ Todo listo.' if ok else '✗ Falta lo marcado con ✗.'); return ok
def instalar():
    e = estado(); fuera = [(n, c) for n, ok, c in e[:4] if not ok]
    if fuera: print('Antes instala esto en tu ordenador y vuelve a probar:'); [print(f'  · {n}: {c}') for n, c in fuera]; sys.exit(1)
    if not e[4][1]:
        print('· piezas de Python (unos minutos, ~1 GB)…', flush=True)
        if not os.path.exists(PY): corre([sys.executable, '-m', 'venv', ENV])
        corre([PY, '-m', 'pip', 'install', '-q', '--upgrade', 'pip']); corre([PY, '-m', 'pip', 'install', '-q', *PIP])
    if not e[5][1]: print('· piezas de Node…', flush=True); corre(['npm.cmd' if os.name == 'nt' else 'npm', 'install', '--silent', '--no-fund', '--no-audit'], cwd=AQUI)
    if not e[6][1]: baja_modelo()
    if not comprobar(): sys.exit(1)
def baja_modelo():
    import hashlib, urllib.request
    d = os.path.join(CASA, 'modelos'); os.makedirs(d, exist_ok=True); f = os.path.join(d, MODELO['nombre']); h = hashlib.sha256(); print(f"· modelo de recorte ({MODELO['mb']} MB) de su página oficial…", flush=True)
    with urllib.request.urlopen(MODELO['url'], timeout=60) as r, open(f + '.parte', 'wb') as o:
        while b := r.read(1 << 20): o.write(b); h.update(b)
    if h.hexdigest() != MODELO['sha']: os.remove(f + '.parte'); para('el modelo no ha llegado bien (la huella no coincide). Vuelve a probar.')
    os.replace(f + '.parte', f)

# ── proyecto ──
def prepara(P):
    os.makedirs(f'{P}/trabajo', exist_ok=True); os.makedirs(f'{P}/img', exist_ok=True); shutil.copytree(os.path.join(SKILL, 'motor'), f'{P}/motor', dirs_exist_ok=True); shutil.move(f'{P}/motor/index.html', f'{P}/index.html')
    if not os.path.exists(f'{P}/reel.js'): shutil.copy(os.path.join(SKILL, 'ejemplo', 'reel.js'), f'{P}/reel.js')
def node(P, *a, voz=False):
    r = subprocess.run(['node', os.path.join(AQUI, 'render.mjs'), P, *map(str, a)], stdout=None if voz else subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
    if r.returncode: print((r.stderr or '').strip()); sys.exit(r.returncode)
def info(P): node(P, 'info'); return lee(f'{P}/trabajo/info.json')
def momentos(I, n=16):
    """Los instantes que mejor cuentan el reel: el primero, justo después de cada cambio y el último."""
    l = [0.0]; [l.append(round(m + .45, 2)) for m in I['momentos'] if m + .45 < I['dur'] - .1 and m + .45 - l[-1] > .35]; l.append(round(I['dur'] - .1, 2)); return l if len(l) <= n else [l[round(i * (len(l) - 1) / (n - 1))] for i in range(n)]
def hoja(P, ts=None):
    import recorte; I = info(P); ts = ts or momentos(I); recorte.fotogramas(P, I, None if len(ts) > 60 else ts); node(P, 'hoja', ','.join(map(str, ts))); import cv2, numpy as np; fs = []
    for i, t in enumerate(ts): f = cv2.resize(cv2.imread(f'{P}/trabajo/hoja/{i:03d}.jpg'), (360, 640), interpolation=cv2.INTER_AREA); cv2.rectangle(f, (0, 0), (104, 34), (41, 26, 7), -1); cv2.putText(f, f'{t:.2f} s', (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1, cv2.LINE_AA); fs.append(f)
    c = min(8, len(fs)) if len(fs) > 5 else len(fs); fs += [np.zeros_like(fs[0])] * (-len(fs) % c); s = f'{P}/hoja.jpg'; cv2.imwrite(s, np.vstack([np.hstack(fs[i:i + c]) for i in range(0, len(fs), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('✓ ' + s); revisa(P, I)
def sonrisas(P):
    """Hoja de caras para elegir el primer fotograma: ojos abiertos y sonriendo."""
    import cv2, numpy as np; from comun import cuadros; d = lee(f'{P}/trabajo/palabras.json'); C = lee(f'{P}/trabajo/encuadre.json')['caras']; n = min(40, len(C['caja'])); el = [round(i * (len(C['caja']) - 1) / max(1, n - 1)) for i in range(n)]; paso = round(C['paso'] * d['fps']); fs = {}
    for i, im in enumerate(cuadros(f'{P}/trabajo/toma.mov')):
        k = i // paso
        if i % paso == 0 and k in el: x, y, w, h = C['caja'][k]; m = max(w, h) * .62; cx, cy = x + w / 2, y + h / 2; r = im[int(max(0, cy - m)):int(cy + m), int(max(0, cx - m)):int(cx + m)]; r = cv2.resize(r, (240, 240), interpolation=cv2.INTER_AREA); cv2.rectangle(r, (0, 0), (84, 28), (41, 26, 7), -1); cv2.putText(r, f"{i / d['fps']:.2f}", (8, 21), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1, cv2.LINE_AA); fs[k] = r
    l = list(fs.values()); l += [np.zeros_like(l[0])] * (-len(l) % 8); cv2.imwrite(f'{P}/caras.jpg', np.vstack([np.hstack(l[i:i + 8]) for i in range(0, len(l), 8)])); print(f'✓ {P}/caras.jpg · elige una con los ojos abiertos y sonriendo, y ponla en reel.js: primero(<segundo>)')
def revisa(P, I):
    ts = sorted({round(x, 2) for x in [i * .4 for i in range(int(I['dur'] / .4) + 1)] + [m + d for m in I['momentos'] for d in (-.18, .02, .16, .3)] if 0 <= x < I['dur']}); import recorte; recorte.fotogramas(P, I); node(P, 'revisa', ','.join(map(str, ts))); l = lee(f'{P}/trabajo/revisa.json'); v = {}
    for x in l: v.setdefault((x['tipo'], x['que']), []).append(x)
    v = {k: x for k, x in v.items() if max(y['t'] for y in x) - min(y['t'] for y in x) > .3 or (k[0] == 'cara' and max(y['cuanto'] for y in x) > .15)}   # un roce de un instante no cuenta
    for (tp, q), xs in v.items():
        a, b = min(x['t'] for x in xs), max(x['t'] for x in xs); print(f"  ⚠ «{q}» " + (f"te tapa la cara ({max(x['cuanto'] for x in xs):.0%})" if tp == 'cara' else 'se sale de la zona segura') + f' entre {a:.1f} y {b:.1f} s')
    if not v: print('✓ Nada te tapa la cara ni se sale del cuadro.')
    return not v
def video(P, fino, mus, trozo=None):
    import recorte, sonido; I = info(P); recorte.fotogramas(P, I); x, y = trozo or (0, I['dur']); y = min(y, I['dur']); nom = 'TROZO' if trozo else 'REEL'
    if not 0 <= x < y: para('ese trozo no existe: el reel dura ' + format(I['dur'], '.1f') + ' s')
    print(f"· grabando {y - x:.1f} s a {I['fps'] * 2:.0f} f/s…"); m = f'{P}/trabajo/mudo.mp4'; node(P, 'video', m, 4 if fino else 1, x, y, voz=True); a = sonido.mezcla(P, I, mus); n = 1
    while os.path.exists(f'{P}/{nom}-v{n}.mp4'): n += 1
    s = f'{P}/{nom}-v{n}.mp4'; corre(['ffmpeg', '-v', 'error', '-y', '-i', m, '-ss', x, '-t', y - x, '-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', 48000, '-shortest', '-movflags', '+faststart', s]); d = sonda(s); L, tp = sonido.lufs(s)
    mal = [x for x, si in ((f"mide {d['w']}×{d['h']}", (d['w'], d['h']) != (W, H)), (f"dura {d['dur']:.1f} s y tenía que durar {y - x:.1f}", abs(d['dur'] - y + x) > .15), (f'suena a {L:.1f} LUFS', not trozo and abs(L + 14) > .7)) if si]; print(f"✓ {s} · {d['dur']:.1f} s · {d['fps']:.0f} f/s · {L:.1f} LUFS · {os.path.getsize(s) / 1e6:.0f} MB" if not mal else '⚠ revisa: ' + '; '.join(mal))

if __name__ == '__main__':
    a = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter, description=__doc__); a.add_argument('paso'); a.add_argument('resto', nargs='*'); a.add_argument('--idioma', default='es'); a.add_argument('--fino', action='store_true'); a.add_argument('--musica', default='ritmo'); a.add_argument('--trozo', type=lambda s: tuple(float(x) for x in s.split(','))); o = a.parse_args(); r = o.resto
    if o.paso == 'comprobar': sys.exit(0 if comprobar() else 1)
    if o.paso == 'instalar': instalar(); sys.exit()
    if os.path.exists(PY) and os.path.realpath(sys.prefix) != os.path.realpath(ENV): sys.exit(subprocess.run([PY, *sys.argv]).returncode)   # sigue con el Python que tiene las piezas
    if not r: para('dime la carpeta del proyecto')
    P = os.path.abspath(r[0]).replace('\\', '/')
    if o.paso != 'mira' and not os.path.exists(f'{P}/trabajo'): para('no encuentro el proyecto ' + P)
    if o.paso == 'mira':
        if len(r) < 2 or not os.path.exists(r[1]): para('no encuentro el vídeo')
        prepara(P); import toma; toma.mira(P, os.path.abspath(r[1]), o.idioma)
    elif o.paso == 'corta': import toma; toma.corta(P, r[1:])
    elif o.paso == 'recorta': import recorte; recorte.recorta(P)
    elif o.paso == 'portadas': import toma; toma.portadas(P, r[1] if len(r) > 1 else para('dime la carpeta'))
    elif o.paso == 'caras': sonrisas(P)
    elif o.paso == 'motor': prepara(P); print('✓ motor actualizado')
    elif o.paso == 'hoja': hoja(P, [float(x) for x in r[1].split(',')] if len(r) > 1 else None)
    elif o.paso == 'ver': import recorte; recorte.fotogramas(P, info(P)); from pathlib import Path; u = Path(f'{P}/index.html').as_uri() + '#ver'; webbrowser.open(u); print('✓ vista previa: ' + u)
    elif o.paso == 'video': video(P, o.fino, o.musica, o.trozo)
    else: para('no conozco ese paso: ' + o.paso)
