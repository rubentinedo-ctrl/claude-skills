# © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
"""Voz + música que baja cuando hablas + efectos, todo sintetizado aquí (no hay sonidos de nadie), a −14 LUFS."""
import json, os, subprocess, wave
import numpy as np
from comun import *
SR = 48000; R = np.random.default_rng(7)
def carga(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()
def eje(d): return np.arange(int(d * SR)) / SR
def cae(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def baja(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def ruido(t): return R.standard_normal(len(t))
def tono(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def whoosh(o): t = eje(.5); r = ruido(t); u = t / t[-1]; return (baja(r, 24) * (1 - u) + (r - baja(r, 3)) * u * .5) * np.sin(np.pi * u) ** 2 * .34
def swoosh(o): t = eje(.32); r = ruido(t); u = t / t[-1]; return (baja(r, 10) - baja(r, 60)) * np.sin(np.pi * u) ** 2 * .42
def pop(o): t = eje(.12); return tono(900 * np.exp(-t * 30) + 380) * cae(t, .002, .035) * .34
def click(o): t = eje(.05); r = ruido(t); return (r - baja(r, 5)) * cae(t, .0004, .005) * .34 + tono(np.full(len(t), 1900.)) * cae(t, .0005, .008) * .15
def impacto(o): t = eje(.7); return (tono(110 * np.exp(-t * 6) + 42) * cae(t, .003, .22) * .75 + baja(ruido(t), 4) * cae(t, .001, .03) * .25) * .6
def teclado(o):
    d = o.get('dura', .75); x = np.zeros(int((d + .05) * SR)); i = 0
    while i < d * SR - 900: c = R.standard_normal(900) * cae(np.arange(900) / SR, .0005, .004); x[i:i + 900] += (c - baja(c, 5)) * R.uniform(.12, .22); i += int(SR * R.uniform(.045, .09))
    return x
def letras(o):                                                                  # el «bip bip» del cuadro de diálogo
    d = o.get('dura', .8); x = np.zeros(int((d + .06) * SR)); i = 0
    while i < d * SR: t = eje(.034); s = np.sign(np.sin(2 * np.pi * R.choice([620, 660, 700]) * t)) * cae(t, .001, .016) * .10; x[i:i + len(s)] += s[:len(x) - i]; i += int(.062 * SR)
    return baja(x, 4)
def moneda(o): t = eje(.55); return baja(sum(np.where(t >= d, np.sign(tono(np.full_like(t, f))) * .5 + tono(np.full_like(t, f * 2)) * .5, 0) * np.exp(-np.clip(t - d, 0, 9) / .10) for f, d in ((880., 0), (1108.7, .06), (1661.2, .12))), 5) * .085
def notificacion(o): t = eje(.7); return sum(np.where(t > s, np.sin(2 * np.pi * f * (t - s)) * np.exp(-np.maximum(0, t - s) / .16), 0) for f, s in ((880, 0), (1318.5, .09))) * .17
def desorden(o): t = eje(.7); return baja(np.sign(tono(300 + 260 * np.sin(2 * np.pi * 7 * t) - 180 * t)), 6) * cae(t, .01, .4) * .13
def papel(o): t = eje(.3); r = ruido(t); u = t / t[-1]; return (r - baja(r, 4)) * np.abs(baja(R.standard_normal(len(t)), 700)) * 26 * np.sin(np.pi * u) * .15
def foto(o): t = eje(.2); x = np.zeros(len(t)); r = ruido(t); h = lambda s: np.where(t > s, np.exp(-np.maximum(0, t - s) / .007), 0); return (r - baja(r, 6)) * (h(0) + h(.075) * .8) * .30
def lapiz(o): t = eje(.42); r = ruido(t); return (baja(r, 3) - baja(r, 14)) * (.45 + .55 * np.abs(np.sin(2 * np.pi * 5.5 * t))) * np.sin(np.pi * t / t[-1]) ** .6 * .15
FX = dict(whoosh=whoosh, swoosh=swoosh, pop=pop, click=click, impacto=impacto, teclado=teclado, letras=letras, moneda=moneda, notificacion=notificacion, desorden=desorden, papel=papel, foto=foto, lapiz=lapiz)

def musica(dur, estilo):
    """Base sencilla hecha con código. «ritmo» empuja; «suave» acompaña."""
    bpm, prog = (108, [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]) if estilo == 'ritmo' else (82, [[53, 57, 60, 64], [55, 59, 62, 66], [52, 55, 59, 62], [57, 60, 64, 67]])
    p = 60 / bpm; x = np.zeros(int((dur + 2) * SR)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def pon(s, a): i = int(a * SR); s = s[:max(0, len(x) - i)]; x[i:i + len(s)] += s
    for c in range(int(dur / (4 * p)) + 1):
        ac, a = prog[c % 4], c * 4 * p; t = eje(4 * p); al = np.minimum(1, t / .3) * np.minimum(1, (4 * p - t) / .25)
        pon(sum(np.sin(2 * np.pi * hz(m) * t + .6 * np.sin(2 * np.pi * hz(m) * 2 * t) * np.exp(-t * 1.5)) for m in ac) * al * (.55 + .45 * np.exp(-t * 1.2)) * .05, a)
        for k in ((0, 1.5, 2.5) if estilo == 'ritmo' else (0, 2.5)): t = eje(p * .9); pon((np.sin(2 * np.pi * hz(ac[0] - 24) * t) + .3 * np.sin(4 * np.pi * hz(ac[0] - 24) * t)) * cae(t, .006, .3) * .26, a + k * p)
        for k in ((0, 2, 2.75) if estilo == 'ritmo' else (0, 1.75)): t = eje(.35); pon(tono(120 * np.exp(-t * 26) + 46) * cae(t, .002, .12) * .5, a + k * p)
        for k in (1, 3): t = eje(.2); pon((baja(ruido(t), 3) * cae(t, .001, .05) * .2 + tono(np.full(len(t), 190.)) * cae(t, .001, .04) * .12), a + k * p)
        for k in range(8): t = eje(.05); r = ruido(t); pon((r - baja(r, 4)) * cae(t, .0005, .012 + .01 * (k % 2)) * (.045 if k % 2 else .028), a + (k + (.12 if k % 2 else 0)) * p / 2)
        if estilo == 'ritmo' and c % 2:
            for k, m in enumerate((0, 2, 1, 3, 2, 3)): t = eje(.5); pon(np.sin(2 * np.pi * hz(ac[m] + 12) * t) * cae(t, .002, .12) * .05, a + k * p * .5 + p)
    x[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR)); return x.astype(np.float32)

def mezcla(P, info, mus='ritmo', db=-21):
    T = f'{P}/trabajo'; dur = info['dur']; n = int(dur * SR); voz = np.zeros(n, np.float32); v = carga(f'{T}/voz.wav'); voz[:min(n, len(v))] = v[:n]; sal = np.zeros(n, np.float32)
    nivel = lambda x: np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) if (np.abs(x) > .01).any() else 1; voz *= .12 / nivel(voz); sal += voz; m = None
    if mus and mus != 'sin':
        ruta = os.path.join(P, mus); m = musica(dur, mus) if mus in ('ritmo', 'suave') else carga(ruta) if os.path.exists(ruta) else para(f'no encuentro la música «{mus}». Usa ritmo, suave, sin o un archivo de tu carpeta')
        if len(m) < n: m = np.tile(m, n // len(m) + 1)
        m = m[:n] * (.12 / nivel(m)) * 10 ** (db / 20) * 2.2; k = int(.18 * SR); e = np.convolve(np.abs(voz), np.ones(k) / k, 'same'); e = np.clip(e / (np.percentile(e, 85) + 1e-9), 0, 1); m *= 1 - .5 * e; f = min(n, int(1.2 * SR)); m[-f:] *= np.linspace(1, 0, f); sal += m
    for c in info['sonidos']:
        s = FX[c['tipo']](c).astype(np.float32) * c['fuerza'] * .8; i = int(c['t'] * SR); s = s[:max(0, n - i)]; sal[i:i + len(s)] += s
    sal /= max(1, np.abs(sal).max() / .95); c = f'{T}/_crudo.wav'
    with wave.open(c, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sal * 32767).astype(np.int16).tobytes())
    g = -14 - lufs(c)[0]
    for _ in range(4):
        corre(['ffmpeg', '-v', 'error', '-y', '-i', c, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample=48000', '-ac', 2, '-c:a', 'pcm_s16le', f'{T}/mezcla.wav']); d = -14 - lufs(f'{T}/mezcla.wav')[0]
        if abs(d) < .3: break
        g += d
    os.remove(c); return f'{T}/mezcla.wav'
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; d = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); return float(d['input_i']), float(d['input_tp'])
