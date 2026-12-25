---
name: edita-hablando
description: Edita un reel vertical de alguien hablando a cámara (vídeo propio o avatar) solo con lo que la persona pide en palabras normales, sin abrir ningún programa de edición. Corta silencios, separa a la persona del fondo, pone palabras gigantes detrás de la cabeza, cambia el lugar donde está (playa, nieve, fondo del mar, planeta, videojuego, ciudad o una foto suya), hace girar fotos o vídeos a su alrededor, la convierte en portada de revista, dibuja garabatos, añade mascota, subtítulos, sonidos y música, y entrega el MP4 listo para Instagram, TikTok o Shorts. Úsala cuando pidan «edita este vídeo», «edítame el reel», «ponme en la playa», «pon la palabra detrás de mi cabeza», «haz que mis vídeos giren a mi alrededor», «hazme portada de revista», «edita hablando», o quieran cambiar algo de un reel hecho con esta skill.
---

# Edita hablando

La persona trae una toma hablando a cámara y dice qué quiere ver. Tú escribes un `reel.js` corto en el que **cada
efecto se ancla a una palabra que se dice**, y el motor lo graba. Nada se coloca a mano por segundos.

`<skill>` es la carpeta de este archivo. En Windows usa `python`; en Mac, `python3`. Habla en el idioma de la persona y
sin jerga: puede no haber editado nunca. Antes de cada paso di en una frase qué vas a hacer.

## 0 · Comprobar el equipo (solo la primera vez)
`python3 <skill>/scripts/edita.py comprobar`. Si falta algo, **explica qué es y pide permiso** antes de seguir:
- Python 3.10+, ffmpeg, Node 18+ y Google Chrome los instala la persona (el comando sale en pantalla).
- `edita.py instalar` pone el resto en `~/.edita-hablando` y descarga de su página oficial el modelo que recorta a la
  persona (103 MB, licencia GPL-3.0). En total ocupa alrededor de 1 GB. El vídeo se procesa en el ordenador y no se
  sube a ningún sitio; tú solo lees el texto de lo que dice y miras hojas con algunos fotogramas.

## 1 · Escuchar la toma
Crea la carpeta del reel donde diga la persona y ejecuta
`python3 <skill>/scripts/edita.py mira <reel> <video>`. Devuelve lo que se oye, con su segundo, y qué trozos propone dejar.
- Lee el texto entero. Si hay frases repetidas o tomas falsas, quita ese tramo en `trabajo/cortes.json`.
- Nombres mal oídos: se corrigen en el paso siguiente («oído=correcto»).
- Si no dijo qué quiere, propón: un estilo por idea del guion (tabla de abajo) y espera su sí. **Acordad la edición antes de grabar.**
- Si en el vídeo nombra algo que se podría enseñar y no lo pidió («méteme en un videojuego», «gira», «revista»), díselo y
  pregunta si lo quiere: si la voz lo promete y no se ve, el reel parece incompleto.

## 2 · Cortar y separar del fondo
```
python3 <skill>/scripts/edita.py corta <reel> ["dueto=Duet" …]
python3 <skill>/scripts/edita.py recorta <reel>
python3 <skill>/scripts/edita.py caras <reel>
```
Mira `caras.jpg` y elige el segundo con **ojos abiertos y sonriendo**: es lo que se ve en pausa y en la cuadrícula del
perfil. Va en `reel.js` como `primero(<segundo>)`.

## 3 · Escribir `reel.js`
Antes de escribir, lee la ficha de cada estilo que vayas a usar:

| Lo que pide la persona | Función | Ficha |
|---|---|---|
| «Pon la palabra X gigante detrás de mí» | `titular`, `detras`, `golpe` | `referencias/palabra-gigante.md` |
| «Haz que mis vídeos/ideas giren a mi alrededor» | `girar` | `referencias/orbita.md` |
| «Llévame a la playa / al mar / a mi oficina» | `lugar` | `referencias/viaje.md` |
| «Méteme en un videojuego» | `lugar('videojuego')` + `dialogo` | `referencias/videojuego.md` |
| «Hazme portada de revista» | `portada` | `referencias/portada.md` |
| «Dibújalo a mano», «rodea esa palabra» | `garabato`, `dibuja` | `referencias/garabato.md` |
| «Escribe lo que pido», «tacha esto», «ponlo en lista», mascota, cierre | `orden`, `tachar`, `lista`, `tarjeta`, `mascota`, `comenta`, `firma`… | `referencias/piezas.md` |

Reglas del plan:
- `camaras([['ancla','tipo',zoom inicial,zoom final], …])` va lo primero; la primera ancla es `0`. Los zooms son opcionales
  (1 = sin acercar; 1.02 → 1.07 es un acercamiento suave). Ejemplo: `camaras([[0,'abierto'],['mira','cerca',1.02,1.07]])`. `'cerca'` = plano normal; `'abierto'` = la toma casi entera, con su mesa y su habitación;
  `'lejos'` = encogido en una tarjeta (para `girar`). Alternar `'abierto'` y `'cerca'` parece grabado con dos cámaras.
- **`'abierto'` es para cuando se ve su propio sitio** (palabra gigante, girar, mascota, cierre). `lugar` y `portada` van
  siempre en `'cerca'`: al quitar el fondo, la mesa se cortaría. Si la toma ya es cerrada, `'abierto'` se ve como `'cerca'`.
- **Anclas:** `'fondo'` cuando empieza a decirlo · `'fondo>'` cuando acaba · `'que#2'` la segunda vez · `'otro lugar'` una
  frase. La palabra tiene que estar tal cual se oye; si no, el motor se para y enseña lo que se oye.
- Un cambio visual cada 2–4 s. **Una sola idea protagonista por momento**: si hay palabra gigante, no metas además lista.
- Un solo color de acento. Para la marca de la persona: `colores({claro:'#…',fuerte:'#…',oscuro:'#…'})` al principio.
- Dos o tres estilos por reel. Los seis juntos solo si el reel va de enseñar estilos.
- Fotos y logos de la persona, en `img/`. `edita.py portadas <reel> <carpeta>` saca una imagen de cada vídeo suyo.
- No pongas a nadie en un sitio real reconocible ni con otra gente como si fuera verdad, y no uses fotos de terceros sin permiso.

## 4 · Revisar antes de grabar
`python3 <skill>/scripts/edita.py hoja <reel>` → **mira `hoja.jpg`**. Comprueba: se lee en un móvil, nada tapa los ojos ni
la boca, cada cosa sale cuando se dice y el primer fotograma favorece. Corrige los avisos ⚠. Para mirar un momento concreto:
`hoja <reel> 3.2,3.4,3.6`. Con `ver <reel>` la persona lo ve en el navegador, con voz.
**Enséñale la hoja y espera su sí.**

## 5 · Grabar
`python3 <skill>/scripts/edita.py video <reel>` (con `--fino` añade desenfoque de movimiento: tarda más del doble; úsalo para el
definitivo). Música: `--musica ritmo` (por defecto) · `suave` · `sin` · `archivo.mp3`. Sale `REEL-v1.mp4`: 1080×1920, el doble de
imágenes por segundo que la toma, a −14 LUFS y listo para subir. Cada versión tiene su número; no se pisa la anterior.
Para enseñar solo un momento sin esperar al reel entero: `video <reel> --trozo 6,10.5` → `TROZO-v1.mp4`.

Entrega el MP4 y una descripción corta que dé curiosidad sin repetir el guion.

## Cambiar algo
Traduce la petición a una línea del plan y toca solo eso: «más tarde», «otra palabra», «quita la mascota», «en azul».
Vuelve a sacar la hoja de ese momento, enséñala y graba.

## Si algo falla
| Lo que pasa | Qué hacer |
|---|---|
| «ancla perdida: «X»» | Esa palabra no se oye así. Usa la que sale en la lista o corrígela con `corta <reel> "oído=correcto"` |
| Al fondo se le ve un halo o falta un trozo de pelo | La toma tiene poca luz o el fondo es del color de la ropa. Usa `titular` y `garabato` en vez de `lugar` |
| Hay una mesa delante y el cuerpo parece flotar | Con `lugar`, usa `cerca`: la mesa queda casi fuera. Para enseñar la mesa, plano `abierto` sin cambiar de sitio |
| La palabra gigante queda pequeña | Es larga. Elige una de 3 a 7 letras |
| Va lento al recortar | Sin tarjeta gráfica tarda varios minutos por cada 10 s. Es normal; lo ya hecho se guarda |
| `instalar` se corta | Vuelve a lanzarlo: sigue donde iba y comprueba que el modelo llegó entero |
