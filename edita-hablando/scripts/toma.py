# © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
"""Prepara la toma: la pone en vertical, saca las palabras con su segundo, propone cortes y los aplica."""
import os, re, shutil, subprocess
from comun import *

# ── 1 · mirar ──
def _vertical(v, sal, s):
    """1080×1920 a fotogramas constantes (25, 30 o la mitad de 50/60) y sonido a 48 kHz."""
    fps = min((24, 25, 30), key=lambda f: min(abs(s['fps'] - f), abs(s['fps'] / 2 - f))); f = []
    if s['hdr']: f.append('zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv')
    k = s['w'] / s['h']
    if k > .5626: f.append(f"crop=ih*9/16:ih:{_centro(v, s)}:0")     # horizontal o cuadrada: recorta alrededor de tu cara
    f += ['scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos', 'crop=1080:1920', f'fps={fps}', 'format=yuv420p']
    g = _tuerce(v, s)
    if abs(g) >= 1.2: f.insert(-1, f'rotate={-g:.3f}*PI/180:ow=iw:oh=ih:c=black,scale=iw*{1+abs(g)*.032:.4f}:-2,crop=1080:1920'); print(f'  · la toma estaba torcida {g:+.1f}°: enderezada')
    corre(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', ','.join(f), '-c:v', 'libx264', '-crf', 13, '-preset', 'veryfast', '-c:a', 'pcm_s16le', '-ar', 48000, '-ac', 1, sal]); return fps
def _caras(v, s, n=9):
    import cv2; det = detector(); sal = []
    k = 640 / max(s['w'], s['h']); w, h = round(s['w'] * k) // 2 * 2, round(s['h'] * k) // 2 * 2; det.setInputSize((w, h))
    for i in range(n):
        for im in cuadros(v, w=w, h=h, ss=s['dur'] * (i + .5) / n, n=1):
            _, c = det.detect(im)
            if c is not None: sal.append([float(x) / k for x in max(c, key=lambda x: x[2] * x[3])[:14]])
    return sal
def _centro(v, s):
    c = sorted(x[0] + x[2] / 2 for x in _caras(v, s)); w = s['h'] * 9 / 16; m = c[len(c) // 2] if c else s['w'] / 2
    return round(min(max(0, m - w / 2), s['w'] - w))
def _tuerce(v, s):
    """Grados que está torcida la cámara, según la habitación (marcos, estantes, esquinas). Los ojos no sirven: ladear la cabeza no es una toma torcida."""
    g = _verticales(v, s); return g if g is not None and abs(g) < 9 else 0
def _verticales(v, s, n=4):
    """Inclinación media de las líneas casi verticales largas, a izquierda y derecha de la imagen (así la perspectiva se compensa). None si no hay bastantes."""
    import cv2, math; k = 960 / max(s['w'], s['h']); w, h = round(s['w'] * k) // 2 * 2, round(s['h'] * k) // 2 * 2; lados = ([], [])
    for i in range(n):
        for im in cuadros(v, w=w, h=h, ss=s['dur'] * (i + .5) / n, n=1):
            l = cv2.HoughLinesP(cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.2), 40, 110), 1, math.pi / 720, 60, minLineLength=h * .10, maxLineGap=6)
            for x0, y0, x1, y1 in ([] if l is None else l.reshape(-1, 4).tolist()):
                if y1 < y0: x0, y0, x1, y1 = x1, y1, x0, y0
                g = math.degrees(math.atan2(x0 - x1, y1 - y0)); m = (x0 + x1) / 2 / w
                if abs(g) < 10 and not .34 < m < .66: lados[m > .5].append((g, math.hypot(x1 - x0, y1 - y0)))
    def media(q):
        q = sorted(q); t = sum(x[1] for x in q); a = 0
        for g, z in q:
            a += z
            if a >= t / 2: return g
    r = [media(q) for q in lados if sum(x[1] for x in q) > h * .5]
    return sum(r) / 2 if len(r) == 2 and abs(r[0] - r[1]) < 2.5 else None   # los dos lados tienen que estar de acuerdo
def detector():
    import cv2; return cv2.FaceDetectorYN.create(os.path.join(SKILL, 'motor', 'cara.onnx'), '', (320, 320), .6)

def _oye(wav, idioma):
    """Palabras con su segundo. Va en un proceso aparte (OpenCV y Whisper traen las mismas librerías de video y se molestan)."""
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'oye.py'), wav, idioma], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: para('Whisper ha fallado:\n' + r.stderr[-600:])
    return json.loads(r.stdout.strip().splitlines()[-1])
def _silencios(wav, db=-38, d=.2):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', wav, '-af', f'silencedetect=n={db}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    a, b = (list(map(float, re.findall(k + r': (-?[\d.]+)', o))) for k in ('silence_start', 'silence_end')); return list(zip(a, b + [1e9] * (len(a) - len(b))))
def _ajusta(ws, sil):
    """Whisper alarga las palabras hasta el silencio: las recorta donde de verdad suena la voz."""
    for w in ws:
        for a, b in sil:
            if a - .12 <= w['i'] < b < w['f']: w['i'] = round(b, 3)
            if w['i'] < a < w['f'] - .03 and b >= w['f'] - .02: w['f'] = round(a + .04, 3)
    return ws

def mira(P, v, idioma='es', respiro=.42):
    s = sonda(v)
    if not s['audio']: para('la toma no tiene sonido')
    if s['dur'] > 240: para('la toma dura más de 4 minutos: recórtala antes a la parte que quieres')
    if s['hdr'] and 'zscale' not in corre(['ffmpeg', '-hide_banner', '-filters']): print('  ⚠ la toma es HDR y tu ffmpeg no sabe convertirla: los colores pueden salir lavados. Graba en SDR o cambia de ffmpeg.'); s['hdr'] = False
    print(f"· toma {s['w']}×{s['h']}, {s['fps']:.0f} f/s, {s['dur']:.1f} s"); T = f'{P}/trabajo'; os.makedirs(T, exist_ok=True)
    fps = _vertical(v, f'{T}/entera.mov', s); corre(['ffmpeg', '-v', 'error', '-y', '-i', f'{T}/entera.mov', '-vn', f'{T}/entera.wav'])
    sil = _silencios(f'{T}/entera.wav'); ws = _ajusta(_oye(f'{T}/entera.wav', idioma), sil)
    if not ws: para('no se oye ninguna palabra en la toma')
    dur = sonda(f'{T}/entera.mov')['dur']; tr = []; a = max(0, ws[0]['i'] - .12)                      # un tramo nuevo en cada silencio largo
    for x, y in zip(ws, ws[1:]):
        if y['i'] - x['f'] > respiro: tr.append([round(a, 3), round(x['f'] + .14, 3)]); a = y['i'] - .12
    tr.append([round(a, 3), round(min(dur, ws[-1]['f'] + .55), 3)])
    guarda(f'{T}/entera.json', dict(fps=fps, palabras=ws, dur=dur)); guarda(f'{T}/cortes.json', dict(nota='Tramos que se quedan, en segundos de la toma entera. Quita los intentos fallidos y guarda.', tramos=tr))
    print(f'· {len(ws)} palabras, {len(tr)} tramos con voz ({sum(b - a for a, b in tr):.1f} s de {dur:.1f})\n')
    for n, (a, b) in enumerate(tr): print(f"  {n + 1:2d}  {a:6.2f}–{b:6.2f}  " + ' '.join(w['p'] for w in ws if a - .01 <= w['i'] < b))
    dudas = _repes(ws)
    if dudas: print('\n  ⚠ posibles tomas falsas (empieza dos veces igual):'); [print('    ' + d) for d in dudas]
    print('\nRevisa el texto y los tramos (trabajo/cortes.json) y ejecuta «corta».')
def _repes(ws, n=3):
    l = [nz(w['p']) for w in ws]; sal = []; i = 0
    while i < len(l) - n:
        j = next((j for j in range(i + n, min(len(l) - n + 1, i + 30)) if l[i:i + n] == l[j:j + n]), None)
        if j: sal.append(f"«{' '.join(w['p'] for w in ws[i:i + n])}…» en {ws[i]['i']:.2f} s y otra vez en {ws[j]['i']:.2f} s"); i = j
        else: i += 1
    return sal

# ── 2 · cortar ──
def corta(P, cambios=()):
    T = f'{P}/trabajo'; E = lee(f'{T}/entera.json') or para('primero ejecuta «mira»'); tr = lee(f'{T}/cortes.json')['tramos']; fps = E['fps']; ws = E['palabras']
    for c in cambios:                                                                                   # «dúo=Duet» o «dúo#2=Duet»
        q, _, b = c.partition('='); q, _, n = q.partition('#'); v = 0
        for w in ws:
            if nz(w['p']) == nz(q):
                v += 1
                if not n or v == int(n): w['p'] = b + (re.search(r'[.,:;?!…]+$', w['p']) or [''])[0]
        if not v: para(f'no encuentro «{q}» entre las palabras')
    if cambios: guarda(f'{T}/entera.json', E)
    tr = [[round(a * fps) / fps, round(b * fps) / fps] for a, b in tr]
    if any(b <= a for a, b in tr) or any(y[0] < x[1] - 1e-6 for x, y in zip(tr, tr[1:])): para('los tramos de cortes.json se pisan o están al revés')
    f = ''.join(f"[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, b - a - .012):.4f}:d=0.012[a{i}];" for i, (a, b) in enumerate(tr))
    f += ''.join(f'[v{i}][a{i}]' for i in range(len(tr))) + f'concat=n={len(tr)}:v=1:a=1[v][a]'
    corre(['ffmpeg', '-v', 'error', '-y', '-i', f'{T}/entera.mov', '-filter_complex', f, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', 13, '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', fps, '-c:a', 'pcm_s16le', f'{T}/toma.mov']); corre(['ffmpeg', '-v', 'error', '-y', '-i', f'{T}/toma.mov', '-vn', f'{T}/voz.wav'])
    sal, o, saltos = [], 0, []
    for a, b in tr:
        sal += [dict(p=w['p'], i=round(w['i'] - a + o, 3), f=round(min(w['f'], b) - a + o, 3)) for w in ws if a - .02 <= w['i'] < b]; o += b - a; saltos.append(round(o, 3))
    guarda(f'{T}/palabras.json', dict(palabras=sal, dur=round(o, 3), fps=fps, fotogramas=round(o * fps), saltos=saltos[:-1]))
    for x in ('mate.mkv', 'encuadre.json'):
        if os.path.exists(f'{T}/{x}'): os.remove(f'{T}/{x}')                                         # la toma ha cambiado: el recorte hay que rehacerlo
    shutil.rmtree(f'{T}/f', ignore_errors=True); escribe_palabras(P); print(f'✓ toma de {o:.1f} s con {len(sal)} palabras → trabajo/toma.mov')
def escribe_palabras(P):
    d = lee(f'{P}/trabajo/palabras.json'); E = lee(f'{P}/trabajo/encuadre.json') or {}; d['cabeza'] = E.get('cabeza', 480); d['encuadre'] = E
    with open(f'{P}/trabajo/palabras.js', 'w', encoding='utf-8') as f: f.write('window.PALABRAS=' + json.dumps(d, ensure_ascii=False))

def portadas(P, carpeta, n=8):
    """Saca una imagen vertical de cada video o foto de una carpeta, para que giren a tu alrededor."""
    ext = ('.mp4', '.mov', '.m4v', '.jpg', '.jpeg', '.png', '.webp'); l = sorted((os.path.join(carpeta, x) for x in os.listdir(carpeta) if x.lower().endswith(ext) and not x.startswith('.')), key=os.path.getmtime, reverse=True)[:n]
    if not l: para('no hay videos ni fotos en ' + carpeta)
    os.makedirs(f'{P}/img', exist_ok=True)
    for i, x in enumerate(l): corre(['ffmpeg', '-v', 'error', '-y', *(['-ss', min(1.2, sonda(x)['dur'] / 3)] if x.lower().endswith(ext[:3]) else []), '-i', x, '-frames:v', 1, '-vf', 'scale=520:744:force_original_aspect_ratio=increase:flags=lanczos,crop=520:744', '-update', 1, '-q:v', 3, f'{P}/img/p{i + 1}.jpg']); print(f'  img/p{i + 1}.jpg ← {os.path.basename(x)}')
