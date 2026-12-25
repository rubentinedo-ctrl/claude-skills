# © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
"""El equipo: comprueba que está todo, instala lo que falta y lo va apuntando en ~/.edita-hablando/registro.txt.
Solo usa la biblioteca de Python, para poder arrancar en una computadora vacía."""
import glob, hashlib, json, os, platform, shutil, subprocess, sys, time, urllib.request
from comun import CASA, SKILL, apunta, para, lee, guarda
AQUI = os.path.dirname(os.path.abspath(__file__)); ENV = os.path.join(CASA, 'python'); WIN = os.name == 'nt'; MAC = sys.platform == 'darwin'
PY = os.path.join(ENV, 'Scripts', 'python.exe') if WIN else os.path.join(ENV, 'bin', 'python'); LISTO = os.path.join(CASA, 'listo.json')
RVM = ('rvm_resnet50_fp32.torchscript', 108063684, '072adec3c75a1af773ec35d8b595612f8e3472b7a4b8a210684432b493376852')     # nombre, bytes y huella
RVM_URL = 'https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/'
VOZ_URL = 'https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo/resolve/0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf/'
VOZ = [('config.json', 2263, 'b0253ea6c0d3bea6b1e19e91a02acfd3b53f4467362efcb5a3e6b16c9b3a9b7e'), ('preprocessor_config.json', 340, '7ccc62c6f2765af1f3b46c00c9b5894426835a05021c8b9c01eecb6dfb542711'), ('tokenizer.json', 2710337, '297b13372ac43916285644fb9687add3cc62ee2a1adb60da3dc25cc94c1871fd'),
       ('vocabulary.json', 1068114, 'c69260f2ab26d659b7c398f9a2b2b48ed0df16c3b47d7326782fd9cba71690c1'), ('model.bin', 1617884929, 'e76620f83d5f5b69efd3d87e3dc180c1bd21df9fbebacfd4335e5e1efcc018da')]   # el grande va al final: si está, están todos
PIP = ['numpy>=1.26,<3', 'opencv-python-headless>=4.9,<6', 'torch>=2.4,<2.13', 'faster-whisper>=1.1,<2']   # torch 2.13 y posteriores ya no abren el modelo de recorte
VERSIONES = range(10, 15)                                                                                  # Python 3.10 a 3.14: las que tienen todas las piezas
GESTOR = {   # qué instala cada programa que va fuera de la skill
    'python': (['brew', 'install', 'python@3.12'], ['winget', 'install', '-e', '--id', 'Python.Python.3.12']),
    'ffmpeg': (['brew', 'install', 'ffmpeg-full'], ['winget', 'install', '-e', '--id', 'Gyan.FFmpeg']),     # el ffmpeg normal de Homebrew no convierte el HDR del iPhone
    'node': (['brew', 'install', 'node'], ['winget', 'install', '-e', '--id', 'OpenJS.NodeJS.LTS']),
    'chrome': (['brew', 'install', '--cask', 'google-chrome'], ['winget', 'install', '-e', '--id', 'Google.Chrome'])}
MANO = {'python': 'https://www.python.org/downloads/', 'ffmpeg': 'https://ffmpeg.org/download.html', 'node': 'https://nodejs.org/es/download', 'chrome': 'https://www.google.com/chrome/'}
BREW = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'

def _di(c, t=60, **k):
    """Ejecuta sin romperse: devuelve (salió bien, lo que dijo)."""
    try: r = subprocess.run([str(x) for x in c], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=t, stdin=subprocess.DEVNULL, **k); b = r.returncode == 0; return b, (r.stdout.strip() or r.stderr.strip()) if b else (r.stdout + r.stderr).strip()   # si salió bien, los avisos sobran
    except (OSError, subprocess.TimeoutExpired) as e: return False, str(e)
def carpetas():
    """Los programas recién instalados no salen en el PATH hasta abrir otra sesión: se buscan donde se instalan."""
    L, F = os.environ.get('LOCALAPPDATA', ''), os.environ.get('ProgramFiles', r'C:\Program Files')
    l = ['/opt/homebrew/opt/ffmpeg-full/bin', '/usr/local/opt/ffmpeg-full/bin', '/opt/homebrew/bin', '/usr/local/bin'] if not WIN else [f'{L}\\Microsoft\\WinGet\\Links', *glob.glob(f'{L}\\Microsoft\\WinGet\\Packages\\Gyan.FFmpeg*\\*\\bin'), f'{F}\\nodejs', *glob.glob(f'{L}\\Programs\\Python\\Python31*'), f'{L}\\Microsoft\\WindowsApps']
    a = os.environ.get('PATH', '').split(os.pathsep); n = [x for x in l if os.path.isdir(x) and x not in a]
    if n: os.environ['PATH'] = os.pathsep.join(([x for x in n if 'ffmpeg-full' in x] + a + [x for x in n if 'ffmpeg-full' not in x]))
def _python():
    """Un Python que sirva para las piezas (3.10 a 3.14), aunque el que ejecuta esto sea otro."""
    if sys.version_info[0] == 3 and sys.version_info[1] in VERSIONES: return [sys.executable]
    for v in (12, 13, 11, 14, 10):
        for c in ([f'python3.{v}'], ['py', f'-3.{v}'], [os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs', 'Python', f'Python3{v}', 'python.exe')]):
            if (shutil.which(c[0]) or os.path.exists(c[0])) and _di([*c, '-c', f'import sys; sys.exit(sys.version_info[1] != {v})'], 20)[0]: return c
def _navegador():
    L, F, G = (os.environ.get(x, '') for x in ('LOCALAPPDATA', 'ProgramFiles', 'ProgramFiles(x86)')); l = ['/Applications/Google Chrome.app', '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/opt/google/chrome/chrome', '/Applications/Microsoft Edge.app', '/opt/microsoft/msedge/msedge']
    return next((x for x in l + [f'{b}\\{p}' for p in (r'Google\Chrome\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe') for b in (F, G, L)] if os.path.exists(x)), None)
def _huella(): return hashlib.md5(' '.join(PIP).encode()).hexdigest()[:10]
def _rvm(): return os.path.join(CASA, 'modelos', RVM[0])
def _voz(): return os.path.join(CASA, 'modelos', 'voz')

# ── las comprobaciones: cada una devuelve (bien, detalle) ──
def v_equipo():
    if MAC:
        chip = _di(['sysctl', '-n', 'hw.optional.arm64'])[1] == '1'; v = platform.mac_ver()[0] or '0'
        if not chip: return False, 'esta Mac tiene procesador Intel y las piezas solo existen para chip Apple (M1 o posterior)'
        return (True, f'Mac con chip Apple, macOS {v}') if int(v.split('.')[0]) >= 14 else (False, f'tienes macOS {v} y hace falta macOS 14 o posterior: Ajustes › General › Actualización de software')
    return (True, f'{platform.system()} {platform.release()} · {platform.machine()}') if sys.maxsize > 2 ** 32 else (False, 'hace falta un sistema de 64 bits')
def v_espacio():
    l = shutil.disk_usage(os.path.expanduser('~')).free / 1e9; f = 1.5 if os.path.exists(PY) else 5
    return l > f, f'{l:.0f} GB libres' + ('' if l > f else f': hacen falta {f} GB')
def v_python(): p = _python(); return bool(p), _di([*p, '--version'])[1] if p else f'el tuyo es el {sys.version_info[0]}.{sys.version_info[1]} y sirven del 3.10 al 3.14'
def v_ffmpeg():
    if not (shutil.which('ffmpeg') and shutil.which('ffprobe')): return False, 'no está'
    c = _di(['ffmpeg', '-hide_banner', '-encoders'])[1]
    if 'libx264' not in c: return False, 'el tuyo no sabe guardar en H.264'
    return (True, _di(['ffmpeg', '-version'])[1].split()[2]) if 'zscale' in _di(['ffmpeg', '-hide_banner', '-filters'])[1] else (False, 'el tuyo no convierte los videos HDR del iPhone: saldrían con los colores lavados')
def v_node():
    if not (shutil.which('node') and shutil.which('npm')): return False, 'no está'
    v = _di(['node', '-v'])[1]; n = v.lstrip('v').split('.')[0]; return n.isdigit() and int(n) >= 18, v
def v_chrome(): n = _navegador(); return bool(n), 'Microsoft Edge (también sirve)' if n and 'dge' in n else 'instalado' if n else 'no está'
def v_piezas():
    if not os.path.exists(PY): return False, 'sin instalar'
    b, s = _di([PY, '-c', 'import numpy, cv2, torch, faster_whisper; torch.jit.load; print("torch", torch.__version__)'], 180); return b, s.splitlines()[-1] if b else 'hay que instalarlas otra vez'
def v_node_modules(): b = os.path.isfile(os.path.join(AQUI, 'node_modules', 'playwright-core', 'package.json')); return b, 'instaladas' if b else 'sin instalar'
def v_recorte(): b = os.path.exists(_rvm()) and os.path.getsize(_rvm()) == RVM[1]; return b, 'descargado' if b else 'sin descargar'
def v_voz():
    if not os.path.exists(PY): return False, 'sin descargar'
    b, s = _di([PY, os.path.join(AQUI, 'oye.py'), 'modelo'], 90); b = b and os.path.exists(os.path.join(s.splitlines()[-1], 'model.bin')); return b, 'descargado' if b else 'sin descargar'
# clave, nombre, para qué sirve, cuánto pesa, comprobación
COSAS = [('equipo', 'Tu computadora', 'tiene que poder con las piezas', '', v_equipo), ('espacio', 'Espacio en disco', 'para las piezas y los videos', '', v_espacio), ('python', 'Python 3.10 a 3.14', 'hace funcionar la skill', '~100 MB', v_python), ('ffmpeg', 'ffmpeg', 'corta y guarda el video', '~300 MB', v_ffmpeg), ('node', 'Node 18 o más', 'maneja el navegador que dibuja', '~100 MB', v_node), ('chrome', 'Google Chrome', 'dibuja los efectos', '~600 MB', v_chrome),
         ('piezas', 'Piezas de Python', 'separan a la persona del fondo y oyen la voz', '~850 MB', v_piezas), ('node_modules', 'Piezas de Node', 'conectan con el navegador', '~10 MB', v_node_modules), ('recorte', 'Modelo que te recorta', 'te separa del fondo (Robust Video Matting, licencia GPL-3.0)', '103 MB', v_recorte), ('voz', 'Modelo que entiende tu voz', 'escribe lo que dices con su segundo (Whisper)', '1.6 GB', v_voz)]

def comprobar(prueba=True):
    """Mira todo, lo enseña y, si está completo, hace una prueba real de cada pieza."""
    carpetas(); print(f'Comprobando tu computadora · {len(COSAS)} cosas', flush=True); apunta('— comprobar —'); mal = []
    for i, (k, n, q, g, f) in enumerate(COSAS, 1):
        b, d = f(); mal += [] if b else [k]; t = f"{'✓' if b else '✗'} {n}" + (f' · {d}' if d else '') + ('' if b or k in ('equipo', 'espacio') else f'  (sirve para: {q}; {g})'); print(f'  {i:>2}/{len(COSAS)} {t}', flush=True); apunta(t)
    if mal: print('✗ Falta: ' + ', '.join(n for k, n, *_ in COSAS if k in mal) + ('.' if {'equipo', 'espacio'} & set(mal) else '. Lo pone «edita.py instalar».')); olvida(); return False
    if prueba and not prueba_real(): olvida(); return False
    guarda(LISTO, {'piezas': _huella(), 'voz': _di([PY, os.path.join(AQUI, 'oye.py'), 'modelo'], 90)[1].splitlines()[-1]}); print('✓ Todo listo.'); apunta('✓ todo listo'); return True
def olvida():
    if os.path.exists(LISTO): os.remove(LISTO)
def prueba_real():
    """No basta con que esté instalado: cada pieza hace un trabajo pequeño."""
    import tempfile; print('Probando que funcionan…', flush=True); d = tempfile.mkdtemp(prefix='edita-'); v = os.path.join(d, 'p.mp4')
    P = [('guardar un video', ['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=blue:s=270x480:d=1', '-f', 'lavfi', '-i', 'sine=d=1', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', v]), ('dibujar en el navegador', ['node', os.path.join(AQUI, 'render.mjs'), d, 'prueba']),
         ('separarte del fondo', [PY, '-c', f'import torch; m = torch.jit.load({_rvm()!r}, map_location="cpu").eval(); torch.no_grad().__enter__(); r = m(torch.rand(1, 3, 192, 108), None, None, None, None, 1.0); assert r[1].shape[-1] == 108']), ('entender tu voz', [PY, os.path.join(AQUI, 'oye.py'), v, 'es'])]
    try:
        for n, c in P:
            t = time.time(); b, s = _di(c, 240); m = f"{'✓' if b else '✗'} {n} ({time.time() - t:.0f} s)"; print('     ' + m, flush=True); apunta(m)
            if not b: apunta(s[-1500:]); print(f'✗ No funciona «{n}»:\n{s[-500:]}'); return False
        return True
    finally: shutil.rmtree(d, ignore_errors=True)
def rapido():
    """Al empezar cada paso, en un instante: ¿sigue todo en su sitio?"""
    carpetas(); d = lee(LISTO, {}) or {}
    b = d.get('piezas') == _huella() and os.path.exists(PY) and shutil.which('ffmpeg') and shutil.which('ffprobe') and shutil.which('node') and _navegador() and v_node_modules()[0] and v_recorte()[0] and os.path.exists(os.path.join(d.get('voz', ''), 'model.bin'))
    if not b and not comprobar(): sys.exit(3)

# ── instalar ──
def _fuera(k):
    """Un programa de fuera de la skill, con Homebrew (Mac) o winget (Windows). Devuelve None o lo que tiene que hacer la persona."""
    if not (MAC or WIN): return f'instala {k} con el gestor de tu sistema (por ejemplo: sudo apt install {dict(python="python3 python3-venv", node="nodejs npm").get(k, k)}) o desde {MANO[k]}'
    if not shutil.which('brew' if MAC else 'winget'):
        return f'abre la app Terminal, pega esta línea y escribe tu contraseña cuando la pida (instala Homebrew, que pone lo demás):\n      {BREW}\n    Al terminar, vuelve aquí y di «sigue».' if MAC else f'descárgalo de {MANO[k]} e instálalo. Al terminar, vuelve aquí y di «sigue».'
    c = GESTOR[k][0] if MAC else [*GESTOR[k][1], '--silent', '--accept-source-agreements', '--accept-package-agreements']; apunta('$ ' + ' '.join(c)); b, s = _di(c, 1800); apunta(s[-1500:]); carpetas()
    if not dict((x[0], x[4]) for x in COSAS)[k]()[0]: return f'no se pudo instalar solo. Descárgalo de {MANO[k]}, instálalo y di «sigue».\n      (lo que dijo: {s.splitlines()[-1][:200] if s else "nada"})'
def _piezas():
    if not _di([PY, '-c', 'import pip'])[0]: apunta('entorno de Python nuevo'); b, s = _di([*_python(), '-m', 'venv', '--clear', ENV], 300); b or para('no se pudo preparar Python:\n' + s[-600:])
    for c in (['--upgrade', 'pip'], PIP):
        apunta('$ pip install ' + ' '.join(c)); b, s = _di([PY, '-m', 'pip', 'install', '-q', *c], 3000)
        if not b: apunta(s[-1500:]); para('no se pudieron instalar las piezas de Python (¿se cortó internet?). Vuelve a lanzar «instalar»: sigue donde iba.\n' + s[-500:])
def _node_modules():
    b, s = _di([shutil.which('npm') or 'npm', 'install', '--silent', '--no-fund', '--no-audit'], 600, cwd=AQUI); b or para('no se pudieron instalar las piezas de Node:\n' + s[-500:])
def _baja(url, carpeta, pieza, veces=6):
    """Descarga contando el avance. Si se corta, sigue donde iba; al final comprueba que llegó entero."""
    n, total, sha = pieza; f = os.path.join(carpeta, n); p = f + '.parte'; os.makedirs(carpeta, exist_ok=True); t0 = t = time.time(); dicho = 0; fallo = ''
    if os.path.exists(f) and os.path.getsize(f) == total: return
    for v in range(veces):
        hay = os.path.getsize(p) if os.path.exists(p) else 0
        if hay >= total: break
        try:
            with urllib.request.urlopen(urllib.request.Request(url + n, headers={'Range': f'bytes={hay}-', 'User-Agent': 'edita-hablando'}), timeout=60) as r, open(p, 'ab' if r.status == 206 else 'wb') as o:
                hay = hay if r.status == 206 else 0; ini = hay; t1 = time.time()
                for b in iter(lambda: r.read(1 << 18), b''):
                    o.write(b); hay += len(b)
                    if total > 5e7 and time.time() - t > 10 and hay < total:
                        t = time.time(); m = f'    {hay / total:.0%} · {hay / 1e6:.0f} de {total / 1e6:.0f} MB · quedan unos {max(1, round((total - hay) / max(1, (hay - ini) / (t - t1)) / 60))} min'; print(m, flush=True); apunta(m)
            if hay >= total: break
        except OSError as e: fallo = str(e); apunta(f'descarga cortada en {hay / 1e6:.0f} MB: {e}'); time.sleep(min(20, 2 ** v))
    if not os.path.exists(p) or os.path.getsize(p) < total: para(f'se cortó la descarga ({fallo or "sin conexión"}). Vuelve a lanzar «instalar»: sigue donde iba.')
    h = hashlib.sha256()
    with open(p, 'rb') as o:
        for b in iter(lambda: o.read(1 << 20), b''): h.update(b)
    if h.hexdigest() != sha: os.remove(p); para(f'{n} no llegó bien (la huella no coincide). Vuelve a lanzar «instalar».')
    os.replace(p, f)
def _baja_rvm(): _baja(RVM_URL, os.path.dirname(_rvm()), RVM)
def _baja_voz(): [_baja(VOZ_URL, _voz(), x) for x in VOZ] and None
def instalar():
    """Pone lo que falta, en orden y contándolo. Se puede repetir: lo que ya está no se toca."""
    carpetas(); apunta('— instalar —'); print('Mirando qué falta…', flush=True); falta = []
    for k, n, q, g, f in COSAS:
        b, d = f()
        if b: continue
        if k in ('equipo', 'espacio'): para(f'{n}: {d}')
        falta.append((k, n, q, g))
    if not falta: print('No falta nada.'); return comprobar() or sys.exit(1)
    print(f'Voy a poner {len(falta)}: ' + ', '.join(f'{n} ({g})' for _, n, _, g in falta), flush=True); pend = {}
    for i, (k, n, q, g) in enumerate(falta, 1):
        if k in ('piezas', 'voz') and 'python' in pend or k == 'voz' and 'piezas' in pend or k == 'node_modules' and 'node' in pend: pend[k] = None; continue   # depende de algo que aún no está
        t = time.time(); m = f'Paso {i} de {len(falta)} · {n}: {q} ({g})…'; print(m, flush=True); apunta(m)
        x = {'piezas': _piezas, 'node_modules': _node_modules, 'recorte': _baja_rvm, 'voz': _baja_voz}.get(k, lambda: _fuera(k))()
        if x: pend[k] = x; m = f'✋ {n}: te toca a ti'
        else: m = f'✓ {n} ({time.time() - t:.0f} s)'
        print('  ' + m, flush=True); apunta(m)
    if pend:
        print('\nPara seguir, haz esto en tu computadora:'); [print(f'  · {t}') for t in dict.fromkeys(x for x in pend.values() if x)]; apunta('esperando a la persona: ' + ', '.join(pend)); sys.exit(2)
    if not comprobar(): sys.exit(1)
