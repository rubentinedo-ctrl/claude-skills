# © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
"""Piezas compartidas por todos los pasos."""
import json, os, re, subprocess, sys, time, unicodedata
W, H = 1080, 1920
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASA = os.path.join(os.path.expanduser('~'), '.edita-hablando')           # aquí van los modelos y el entorno de Python
os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR'); os.environ.setdefault('KMP_DUPLICATE_LIB_OK', 'TRUE')                      # en Mac, torch y whisper traen la misma librería
REGISTRO = os.path.join(CASA, 'registro.txt')
def apunta(m):
    """Una línea en el registro, con su hora. Se queda en la computadora y no lleva tu nombre de usuario."""
    try:
        os.makedirs(CASA, exist_ok=True)
        if os.path.exists(REGISTRO) and os.path.getsize(REGISTRO) > 1e6: os.replace(REGISTRO, REGISTRO + '.viejo')
        with open(REGISTRO, 'a', encoding='utf-8') as f: f.write(time.strftime('%Y-%m-%d %H:%M:%S  ') + str(m).replace(os.path.expanduser('~'), '~').strip().replace('\n', '\n' + ' ' * 21) + '\n')
    except OSError: pass
def para(m): print('✗ ' + m); apunta('✗ ' + m); sys.exit(1)
def corre(c, **k):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True, encoding='utf-8', errors='replace', **k)
    if r.returncode: para(f'{os.path.basename(str(c[0]))} ha fallado:\n' + (r.stderr or r.stdout)[-900:])
    return r.stdout
def lee(p, x=None):
    if not os.path.exists(p): return x
    with open(p, encoding='utf-8') as f: return json.load(f)
def guarda(p, d):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
def nz(s): return re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if unicodedata.category(c) != 'Mn'))
def sonda(v):
    d = json.loads(corre(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v])); vi = next((s for s in d['streams'] if s['codec_type'] == 'video'), None)
    if not vi: para('ese archivo no tiene video: ' + v)
    a, b = (vi.get('avg_frame_rate') or '25/1').split('/'); giro = 0
    for x in vi.get('side_data_list', []): giro = int(x.get('rotation', giro) or 0)
    an, al = vi['width'], vi['height']
    if abs(giro) % 180 == 90: an, al = al, an
    return dict(w=an, h=al, fps=float(a) / max(1, float(b)), dur=float(d['format']['duration']), audio=any(s['codec_type'] == 'audio' for s in d['streams']), hdr=vi.get('color_transfer') in ('arib-std-b67', 'smpte2084'))
def cuadros(v, pix='bgr24', ch=3, w=W, h=H, ss=None, n=None):
    """Va dando los fotogramas de un video como matrices."""
    import numpy as np
    q = subprocess.Popen(['ffmpeg', '-v', 'quiet', *(['-ss', str(ss)] if ss else []), '-i', v, *(['-frames:v', str(n)] if n else []), '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', pix, '-'], stdout=subprocess.PIPE); t = w * h * ch
    try:
        while len(b := q.stdout.read(t)) == t: yield np.frombuffer(b, np.uint8).reshape(h, w, ch)
    finally: q.kill(); q.wait()
