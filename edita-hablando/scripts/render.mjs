// © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
// Fotografía el reel con Chrome. Lo llama edita.py:  node render.mjs <proyecto> info | hoja t1,t2,… | revisa | video salida.mp4 [subfotogramas] [desde] [hasta]
import { chromium } from 'playwright-core'; import { spawn } from 'child_process'; import fs from 'fs'; import os from 'os'; import path from 'path'; import { pathToFileURL } from 'url';
const [P, que, a, b] = process.argv.slice(2), T = path.join(P, 'trabajo'), U = pathToFileURL(path.join(P, 'index.html')).href;
const args = ['--allow-file-access-from-files', '--force-color-profile=srgb', '--disable-gpu-vsync', '--hide-scrollbars'];
async function chrome() { for (const o of [{ channel: 'chrome' }, {}, { channel: 'msedge' }]) { try { return await chromium.launch({ ...o, args }) } catch (e) { if (o.channel === 'msedge') { console.error('No encuentro Chrome. Instálalo o ejecuta «edita.py instalar».'); process.exit(4) } } } }
const nav = await chrome();
if (que === 'prueba') { const p = await nav.newPage(); await p.setContent('<b>hola</b>'); const f = await p.screenshot({ type: 'jpeg' }); await nav.close(); process.exit(f.length > 500 ? 0 : 5) }
async function pagina() { const p = await nav.newPage({ viewport: { width: 1080, height: 1920 } }); let mal = ''; p.on('pageerror', e => { mal ||= e.message }); await p.goto(U); try { await p.evaluate(async () => { if (!window.listo) throw new Error('reel.js no ha arrancado'); await window.listo }) } catch (e) { console.error('✗ ' + (mal || e.message.split('\n')[0].replace(/^page\.evaluate: (Error: )?/, ''))); process.exit(2) } return p }
const foto = (p, o) => p.screenshot({ type: 'jpeg', quality: 93, ...o });
const adios = async c => { await nav.close(); process.exit(c || 0) };
const p0 = await pagina(), info = await p0.evaluate(() => window.info);
if (que === 'info') { fs.writeFileSync(path.join(T, 'info.json'), JSON.stringify(info, null, 1)); await adios() }
if (que === 'hoja') { const d = path.join(T, 'hoja'); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true }); let i = 0; for (const t of a.split(',').map(Number)) { await p0.evaluate(t => pinta(t), t); await foto(p0, { path: path.join(d, String(i++).padStart(3, '0') + '.jpg') }) } await adios() }
if (que === 'revisa') { const l = []; for (const t of a.split(',').map(Number)) { await p0.evaluate(t => pinta(t), t); l.push(...await p0.evaluate(t => revisa(t), t)) } fs.writeFileSync(path.join(T, 'revisa.json'), JSON.stringify(l)); await adios() }
if (que === 'video') {
  const FPS = info.fps * 2, sub = +(b || 1), de = Math.round(+(process.argv[6] || 0) * FPS), n = Math.round(+(process.argv[7] || info.dur) * FPS) - de, K = Math.max(1, Math.min(6, Math.floor(os.cpus().length / 2))), d = path.join(T, 'tramos'); await p0.close(); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true }); let hechos = 0; const t0 = Date.now();
  await Promise.all([...Array(K)].map(async (_, k) => {
    const i0 = de + Math.floor(n * k / K), i1 = de + Math.floor(n * (k + 1) / K), p = await pagina(), mezcla = sub > 1 ? [`tmix=frames=${sub}`, `select='eq(mod(n\\,${sub})\\,${sub - 1})'`, `setpts=N/${FPS}/TB`] : [];
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', String(FPS * sub), '-i', '-', '-vf', [...mezcla, 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709'].join(','), '-r', String(FPS), '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', path.join(d, k + '.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = i0; i < i1; i++) { const mueve = sub > 1 && info.momentos.some(x => i / FPS > x - .35 && i / FPS < x + .7); let j; for (let s = 0; s < sub; s++) { if (!s || mueve) { await p.evaluate(([t, c]) => pinta(t, c), [(i + s / sub * .6) / FPS, i / FPS]); j = await foto(p) } if (!ff.stdin.write(j)) await new Promise(r => ff.stdin.once('drain', r)) } if (++hechos % 100 === 0) console.log(`  ${hechos}/${n} · quedan ${Math.round((Date.now() - t0) / hechos * (n - hechos) / 1000)} s`) }
    ff.stdin.end(); const c = await new Promise(r => ff.on('close', r)); if (c) { console.error('✗ ffmpeg ha fallado'); process.exit(3) } await p.close()
  }));
  fs.writeFileSync(path.join(d, 'l.txt'), [...Array(K)].map((_, k) => `file '${k}.mp4'`).join('\n')); const c = await new Promise(r => spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(d, 'l.txt'), '-c', 'copy', a], { stdio: 'inherit' }).on('close', r)); await adios(c)
}
console.error('paso desconocido: ' + que); await adios(1);
