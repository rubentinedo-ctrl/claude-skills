# © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
"""Saca las palabras de un audio con su segundo. Todo se queda en tu computadora:  python oye.py voz.wav es"""
import json, os, subprocess, sys
os.environ.update(CT2_VERBOSE='-1', KMP_DUPLICATE_LIB_OK='TRUE')
CASA = os.path.join(os.path.expanduser('~'), '.edita-hablando', 'modelos', 'voz'); mod = os.environ.get('EDITA_WHISPER') or (CASA if os.path.exists(os.path.join(CASA, 'model.bin')) else 'large-v3-turbo')
if sys.argv[1] == 'modelo':                                   # ¿dónde está el modelo? Vale el de la skill o el que ya tengas de otro programa
    from faster_whisper import download_model
    print(mod if os.path.isdir(mod) else download_model(mod, local_files_only=True)); sys.exit()
import numpy as np
wav, idioma = sys.argv[1:3]; pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.float32).copy()
from faster_whisper import WhisperModel
s, _ = WhisperModel(mod, device='auto', compute_type='int8').transcribe(pcm, language=idioma, word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
print(json.dumps([dict(p=w.word.strip(), i=round(w.start, 3), f=round(w.end, 3)) for x in s for w in x.words if w.word.strip()]))
