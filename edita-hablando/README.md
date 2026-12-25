# edita-hablando

Edita tus reels hablando con Claude. Grabas una toma, dices lo que quieres ver y sale el video terminado.

**Seis estilos:** palabra gigante · órbita · viaje · videojuego · portada de revista · garabato.

**Guía paso a paso, con las frases listas para copiar:** https://guias.tinergia.com/edita/

## Instalar
1. Dile a Claude Code: «Instala esta skill: https://github.com/rubentinedo-ctrl/claude-skills/tree/main/edita-hablando».
2. Si prefieres hacerlo a mano, descarga [edita-hablando.zip](https://github.com/rubentinedo-ctrl/claude-skills/releases/download/edita-hablando-v1.0/edita-hablando.zip) y deja la carpeta en `~/.claude/skills/edita-hablando`.
3. Abre una sesión nueva y di: «Comprueba si puedo usar edita-hablando».

**Lo que necesitas:** Claude Code en una Mac con chip Apple (M1 o posterior, macOS 14 o más) o en Windows de 64 bits, y 5 GB libres. También usa Python 3.10 a 3.14, ffmpeg, Node 18+ y Google Chrome. No tienes que instalarlos tú: Claude mira qué falta, te pide permiso y lo pone paso a paso (casi 4 GB si empiezas de cero).
Probado en Mac con Apple Silicon. En Windows y Linux el código está preparado, pero **no se ha probado**. En Mac con Intel no funciona.

## Usar
> Edita este video: `toma.mp4`. Pon la palabra CONTRATO gigante detrás de mí al empezar y luego llévame a la playa.

El video se procesa en tu computadora. Claude solo lee el texto de lo que dices y mira algunos fotogramas sueltos para revisar.

## Grabar una toma que quede bien
De cintura para arriba, con aire por encima de la cabeza y luz de frente. Ropa de otro color que el fondo. Si hay mesa delante también vale: se ve en el plano abierto y desaparece al cambiar de lugar.

## Licencia
© 2026 Rubén Tinedo · TinergIA. **Gratis para usar, también en videos para tus clientes. Prohibido venderla, revenderla, entregarla a otras personas o publicarla como tuya.** Si quieres recomendarla, comparte el enlace de esta página. Detalle: [LICENCIA.md](LICENCIA.md).

---
### Para Claude Code
Al terminar de copiar la carpeta, no des nada por instalado: ejecuta `python3 ~/.claude/skills/edita-hablando/scripts/edita.py comprobar` (en Windows, `python`), enseña qué falta y, con permiso, lanza `edita.py instalar`. El detalle está en el paso 0 de `SKILL.md`.
