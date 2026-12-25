# © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
"""Te recorta del fondo, calcula el encuadre de las dos cámaras y prepara los fotogramas que usa el reel."""
import os, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
from comun import *
CORONA, LEJOS = 480, 560          # altura de la coronilla en la cámara de cerca y en la de lejos (tiene que coincidir con motor.js)

# ── recorte de la figura ──
def modelo():
    d = os.path.join(CASA, 'modelos'); l = [os.path.join(d, f'rvm_{n}_fp32.torchscript') for n in ('resnet50', 'mobilenetv3')]; r = next((x for x in l if os.path.exists(x)), None)
    return r or para('falta el modelo de recorte: ejecuta «edita.py instalar»')
def recorta(P):
    import torch
    T = f'{P}/trabajo'; d = lee(f'{T}/palabras.json') or para('primero ejecuta «corta»'); sal = f'{T}/mate.mkv'
    ap = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'; m = torch.jit.load(modelo(), map_location=ap).eval(); rec = [None] * 4; t0 = time.time(); n = 0
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(d['fps']), '-i', '-', '-c:v', 'ffv1', sal], stdin=subprocess.PIPE); top, base, col = [], [], []
    with torch.no_grad():
        for im in cuadros(f'{T}/toma.mov', 'rgb24'):
            x = torch.from_numpy(im.copy()).to(ap).permute(2, 0, 1)[None].float().div_(255); _, a, *rec = m(x, *rec, .25); a = (a[0, 0].clamp(0, 1) * 255).byte().cpu().numpy(); q.stdin.write(a.tobytes())
            if n % 5 == 0:
                f = a > 128; fil = f.sum(1)
                if (fil > 40).any(): y = np.where(fil > 40)[0]; top.append(y[0]); base.append(y[-1]); c = f[y[0]:y[0] + 260].any(0); col.append(np.where(c)[0].mean())
            n += 1
            if n == 60: print(f'· recortándote con {ap}: unos {d["fotogramas"] * (time.time() - t0) / 60:.0f} s')
    q.stdin.close(); q.wait()
    if not top: para('no encuentro a nadie en la toma')
    guarda(f'{T}/encuadre.json', encuadre(P, float(np.percentile(top, 20)), float(np.median(base)), float(np.median(col)))); print(f'✓ recorte de {n} fotogramas en {time.time() - t0:.0f} s'); caras(P)
    import toma; toma.escribe_palabras(P)
def encuadre(P, corona, base, centro):
    """Acerca lo justo para que la figura llegue al borde de abajo y la cabeza quede siempre a la misma altura."""
    z = max(1, min(1.7, (H - CORONA) / max(300, base - corona))); dx = W / 2 - centro * z
    if abs(dx - (W - W * z) / 2) > 30 and z < 1.12: z = min(1.12, z + abs(W / 2 - centro) / W * 2); dx = W / 2 - centro * z
    dx = min(0, max(W - W * z, dx)); dy = CORONA - corona * z
    if dy < 0: dy = max(dy, H - H * z)
    ab = _abierto(z, corona, centro); print('· plano abierto: ' + ('disponible' if ab else 'esta toma ya es cerrada; se usará el plano normal'))
    return dict(z=round(z, 4), dx=round(dx, 1), dy=round(dy, 1), corona=corona, base=base, centro=centro, cabeza=round(corona * z + dy), abierto=ab)
def _abierto(z, corona, centro):
    """La toma casi entera, con tu mesa y tu habitación: [zoom, dx, dy, altura de la coronilla]. None si el plano normal ya es así o si no queda sitio para una palabra encima."""
    za = 1.05; dy = max(H - H * za, min(110, CORONA - corona * za)); cab = corona * za + dy
    return None if z < 1.13 or cab < 430 else [za, round(min(0, max(W - W * za, W / 2 - centro * za)), 1), round(dy, 1), round(cab)]
def caras(P):
    """Dónde está la cara cada 0,2 s, para avisar si algo la tapa."""
    from toma import detector
    T = f'{P}/trabajo'; d = lee(f'{T}/palabras.json'); det = detector(); det.setInputSize((360, 640)); paso = max(1, round(d['fps'] / 5)); l = []
    for i, im in enumerate(cuadros(f'{T}/toma.mov', w=360, h=640)):
        if i % paso: continue
        _, c = det.detect(im); l.append([round(float(v) * 3, 1) for v in max(c, key=lambda x: x[2] * x[3])[:4]] if c is not None else (l[-1] if l else None))
    E = lee(f'{T}/encuadre.json'); zl = max(E['z'], (1555 - LEJOS + 8) / max(1, (E['base'] - E['corona']) * .56)) * .56; E['lejos'] = [round(zl, 4), round(W / 2 - E['centro'] * zl, 1), round(LEJOS - E['corona'] * zl, 1)]
    E['caras'] = dict(paso=paso / d['fps'], caja=[x or next((y for y in l if y), [400, 300, 280, 380]) for x in l]); guarda(f'{T}/encuadre.json', E)

# ── luz de cada sitio sobre la figura ──
def _mueve(m, dx, dy): return cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (m.shape[1], m.shape[0]), borderValue=0)
def _borde(a, dx, dy, s): return np.clip(a - cv2.GaussianBlur(_mueve(a, dx, dy), (0, 0), s), 0, 1) * a
def _aguas(i, fps):
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); t = i / fps; v = 0
    for k, (fx, fy, p) in enumerate([(.061, .043, 1.9), (-.047, .066, 2.4), (.083, -.029, 1.4), (.021, .09, 2.9)]): v = v + np.sin(x * fx + y * fy + t * p + 1.7 * np.sin(y * .03 + k + t))
    return cv2.resize(np.exp(-np.abs(v) * 2.6), (W, H))
#        azul verde rojo · luz · color · contraste · y las luces de borde: (color BGR, dx, dy, suavidad, fuerza)
LUZ = {'natural': ((1, 1, 1, 1.02, .98, 1.02), [((1, 1, 1), 16, -10, 14, .35)]), 'noche': ((1.12, .98, .90, .86, .95, 1.10), [((1., .75, .35), 22, -8, 16, .8), ((.45, .75, 1.), -20, -6, 14, .55)]),
       'calida': ((.88, 1, 1.09, 1.08, 1, 1.04), [((.55, .85, 1.), 22, -6, 16, .95), ((.7, .85, 1.), -16, -8, 14, .45)]), 'fria': ((1.16, 1.04, .95, 1.12, .92, 1.08), [((1., .98, .92), -20, -10, 14, .9), ((1., .95, .9), 16, -12, 12, .6)]),
       'agua': ((1.25, 1.1, .62, .92, 1, 1), [((1., 1., .75), 0, -26, 18, .9)]), 'neon': ((1.10, .86, 1.02, .92, .92, 1.10), [((.95, .95, .15), -26, -4, 18, 1.25), ((.85, .15, 1.), 26, -8, 18, 1.25)])}
def ilumina(i, bgr, a, luz, fondo, fps):
    if luz == 'pixel':
        p = 8; w, h = W // p, H // p; q = cv2.resize(bgr, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); m = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA) > .5
        hsv = cv2.cvtColor(np.clip((q - 128) * 1.16 + 138, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255); q = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        by = np.float32([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47; d = np.tile(by, (h // 4 + 1, w // 4 + 1))[:h, :w, None]; q = np.clip(np.round(q / 30 + d * .55) * 30, 0, 255)
        bo = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m; q[bo] = (52, 24, 18); return cv2.resize(np.dstack([q.astype(np.uint8), (m | bo).astype(np.uint8) * 255]), (W, H), interpolation=cv2.INTER_NEAREST)
    c = bgr.astype(np.float32) / 255; l = (c @ np.float32([.114, .587, .299]))[..., None]; (b, g, r, e, s, k), bordes = LUZ[luz]; o = c
    c = np.clip(((l + (c - l) * s) * np.float32([b, g, r]) * e - .5) * k + .5, 0, 1.2)
    if luz == 'agua': c = np.clip(c * .55 + l * np.float32([1.15, 1.05, .42]) * .5, 0, 1.1) + _aguas(i, fps)[..., None] * np.float32([.8, 1., .62]) * (.08 + .20 * l)
    for co, dx, dy, su, f in bordes: c = c + _borde(a, dx, dy, su)[..., None] * np.float32(co) * f * (.35 + .65 * l) * np.clip(1.05 - c, 0, 1)   # donde la piel ya es clara, la luz suma menos: no quema orejas ni mandíbula
    wa = cv2.resize(cv2.GaussianBlur(1 - cv2.resize(a, (W // 4, H // 4)), (0, 0), 5), (W, H)); c = 1 - (1 - np.clip(c, 0, 1)) * (1 - cv2.resize(fondo, (W, H)) * np.clip(wa * 1.1, 0, 1)[..., None] * .26)   # el fondo «se derrama» un poco sobre el borde
    return np.dstack([np.clip(c, 0, 1) * 255, np.clip((a - .10) / .86, 0, 1) * 255]).astype(np.uint8)

# ── fotogramas ──
def _redondo(y0, y1, x0, x1, r):
    m = np.zeros((H * 2, W * 2), np.uint8); a, b, c, d, r = [int(v * 2) for v in (y0, y1, x0, x1, r)]; cv2.rectangle(m, (c + r, a), (d - r, b), 255, -1); cv2.rectangle(m, (c, a + r), (d, b - r), 255, -1)
    for x in (c + r, d - r):
        for y in (a + r, b - r): cv2.circle(m, (x, y), r, 255, -1)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def fotogramas(P, info, solo=None):
    """Solo hace los que faltan: puedes cambiar el reel y volver a llamarlo."""
    T = f'{P}/trabajo'; d = lee(f'{T}/palabras.json'); E = lee(f'{T}/encuadre.json') or para('primero ejecuta «recorta»'); fps, N, D = d['fps'], d['fotogramas'], f'{T}/f'; os.makedirs(D, exist_ok=True); firma = f"{E['z']}·{E['dx']}·{E['dy']}·{E.get('abierto')}·5"
    if (lee(f'{T}/f/firma.json') or {}).get('f') != firma: shutil.rmtree(D); os.makedirs(D); guarda(f'{D}/firma.json', dict(f=firma))
    quiere = {}
    for a, b, c in info['camaras']:
        for i in range(max(0, int(a * fps) - 1), min(N, int(b * fps) + 2)): quiere.setdefault(i, set()).add({'lejos': 'c', 'abierto': 'e'}.get(c, 'ab'))
    fondos = {}
    for k, l in enumerate(info['lugares']):
        im = cv2.imread(os.path.join(P, l['img'])) if l.get('img') else None
        if im is None: para('no puedo abrir el fondo ' + str(l.get('img')))
        h, w = im.shape[:2]; e = max(W / w, H / h); im = cv2.resize(im, (round(w * e), round(h * e))); h, w = im.shape[:2]; im = im[(h - H) // 2:(h - H) // 2 + H, (w - W) // 2:(w - W) // 2 + W]; fondos[k] = cv2.GaussianBlur(cv2.resize(im, (W // 4, H // 4)), (0, 0), 14).astype(np.float32) / 255
        for i in range(max(0, int(l['a'] * fps) - 1), min(N, int(l['b'] * fps) + 2)):
            if 'ab' in quiere.get(i, ()): quiere[i].add((k, l['luz'], os.path.basename(l['img']).split('.')[0]))
    if info.get('primero') is not None:                                                             # la cara de los primeros fotogramas
        i = min(N - 1, int(info['primero'] * fps + 1e-6)); quiere.setdefault(i, set()).update(quiere.get(0, ()))
        if solo is not None: solo = [*solo, info['primero']]
    if solo is not None:
        s = {min(N - 1, max(0, int(t * fps + 1e-6) + j)) for t in solo for j in (-1, 0)}; quiere = {i: q for i, q in quiere.items() if i in s}
    def sale(i, q): return f'{D}/{i:05d}' + (f'-{q}.webp' if q in ('c', 'e') else '-b.webp' if q == 'ab' else f'-b-{q[1]}-{q[2]}.webp')
    falta = {i: [q for q in qs if not os.path.exists(sale(i, q))] for i, qs in quiere.items()}; falta = {i: q for i, q in falta.items() if q}
    if not falta: return
    z, dx, dy = E['z'], E['dx'], E['dy']; M = np.float32([[z, 0, dx], [0, z, dy]]); zl, lx, ly = E['lejos']; ML = np.float32([[zl, 0, lx], [0, zl, ly]]); CT, CB, CL, CR, R = 640, 1555, 238, 843, 60
    MA = _redondo(CT, CB, CL, CR, R); MF = MA.copy(); MF[:CT + R, CL:CR] = 1; MF[:CT, :] = 1; ar = np.clip(_redondo(CT - 4, CB + 4, CL - 4, CR + 4, R + 4) - MA, 0, 1) * .5; rng = np.random.default_rng(1); ruido = rng.normal(0, 1.4, (H, W, 1)).astype(np.float32)
    def pega(p, m): return cv2.warpAffine(p, m, (W, H), flags=cv2.INTER_LANCZOS4 if m[0, 0] > 1.01 else cv2.INTER_AREA if m[0, 0] < .99 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    y0 = max(0, int(np.ceil(dy))); cielo = [None]
    def arriba(p):                                                                                     # si la cabeza estaba muy arriba, la pared sigue por encima
        t = cv2.GaussianBlur(cv2.resize(p[:24].astype(np.float32).mean(0, keepdims=True), (W, 1)), (601, 1), 110); return np.clip(np.repeat(t, y0 + 90, 0) + ruido[:y0 + 90], 0, 255)
    def hace(i, p, m):
        a = m[:, :, 0]; a = np.clip((a.astype(np.float32) / 255 - .16) / .80, 0, 1)
        for q in falta[i]:
            if q == 'c':
                sm, sa = pega(p, ML).astype(np.float32), pega(a, ML); al = np.maximum(MA, sa * MF); so = np.roll(cv2.GaussianBlur(al, (0, 0), 32), 30, 0) * .6; ao = ar + so * (1 - ar); fa = al + ao * (1 - al)
                hu = pega(np.ones((H, W), np.float32), ML)[..., None]; sm = sm * hu + 28 * (1 - hu); fc = (sm * al[..., None] + (255 * ar * (1 - al))[..., None]) / np.maximum(fa, 1e-4)[..., None]
                cv2.imwrite(sale(i, q), np.dstack([np.clip(fc, 0, 255), fa * 255]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 94]); continue
            if q == 'e':                                                                               # plano abierto: el trocito de techo que falta es el reflejo del que hay
                za, ax, ay, _ = E['abierto']; ME = np.float32([[za, 0, ax], [0, za, ay]]); f = cv2.warpAffine(p, ME, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)
                cv2.imwrite(f'{D}/{i:05d}-e.jpg', f, [cv2.IMWRITE_JPEG_QUALITY, 94]); cv2.imwrite(sale(i, q), np.dstack([f, (pega(a, ME) * 255).astype(np.uint8)]), [cv2.IMWRITE_WEBP_QUALITY, 94]); continue
            f, al = pega(p, M), pega(a, M)
            if y0: al[:y0] = 0
            if q == 'ab':
                g = f.astype(np.float32)
                if y0: k = np.linspace(0, 1, 90, dtype=np.float32)[:, None, None]; g[:y0] = cielo[0][:y0]; g[y0:y0 + 90] = cielo[0][y0:] * (1 - k) + g[y0:y0 + 90] * k
                cv2.imwrite(f'{D}/{i:05d}-a.jpg', np.clip(g, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); o = np.dstack([f, (al * 255).astype(np.uint8)])
            else: al[-8:] = al[-9]; o = ilumina(i, f, al, q[1], fondos[q[0]], fps)
            cv2.imwrite(sale(i, q), o, [cv2.IMWRITE_WEBP_QUALITY, 94])
    t0 = time.time(); ul = max(falta); pr = min(falta); hecho = 0; print(f'· preparando {len(falta)} fotogramas…')
    with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as ex:
        fs = []
        for i, (p, m) in enumerate(zip(cuadros(f'{T}/toma.mov'), cuadros(f'{T}/mate.mkv', 'gray', 1))):
            if i > ul: break
            if cielo[0] is None: cielo[0] = arriba(p) if y0 else 0
            if i in falta: fs.append(ex.submit(hace, i, p, m)); hecho += 1
            if len(fs) > 24: fs.pop(0).result()
        [f.result() for f in fs]
    if not os.path.exists(f'{T}/lejos.jpg'): _sala(P)
    print(f'✓ {hecho} fotogramas en {time.time() - t0:.0f} s')
def _sala(P):
    """El fondo de la cámara de lejos: tu propia pared, sin ti y desenfocada."""
    T = f'{P}/trabajo'; p = next(cuadros(f'{T}/toma.mov', n=1)); m = next(cuadros(f'{T}/mate.mkv', 'gray', 1, n=1))[:, :, 0]; s = cv2.resize(p, (270, 480)); k = cv2.resize((cv2.dilate(m, np.ones((61, 61), np.uint8)) > 8).astype(np.uint8) * 255, (270, 480), interpolation=cv2.INTER_NEAREST)
    f = cv2.resize(cv2.GaussianBlur(cv2.inpaint(s, k, 9, cv2.INPAINT_TELEA), (0, 0), 7), (W, H)).astype(np.float32) * .62; f += np.random.default_rng(2).normal(0, 1.6, f.shape); cv2.imwrite(f'{T}/lejos.jpg', np.clip(f, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
