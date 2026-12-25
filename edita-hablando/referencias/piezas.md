# Las demás piezas
```js
primero(9.4);                                                  // la cara de los primeros fotogramas
subtitulos({claves:['gratis','hoy']});                         // esas palabras salen en color
calla('comenta','guía>');                                      // sin subtítulos en ese tramo
colores({claro:'#22D3EE',fuerte:'#06B6D4',oscuro:'#072B47'});  // colores de tu marca
orden('Cámbiame el fondo',{desde:'cámbiame',listo:'fondo>',hasta:'y ya'});            // barra que se escribe con tu voz
tachar([['Premiere','premiere'],['CapCut','capcut']],{hasta:'solo'});                 // [texto, cuándo]
lista([['Verde:','lo normal','verde'],['Rojo:','te cuesta dinero','rojo']],{hasta:'ahora'});
tarjeta({titulo:'Edita *hablando*',lineas:['Copia la frase','Cambia la palabra'],marca:['copias','cambias'],desde:'guía',hasta:'sígueme'});
caos('¡BONITO!',{desde:'bonito',hasta:'sí'});                  // lo que sale cuando se pide mal; siempre en broma
mascota({desde:'claude',saltos:['mira','aquí'],hasta:'sígueme'});
texto('Hecho en casa',{desde:'casa',hasta:'mira',y:300,tam:74});
comenta('GUÍA',{desde:'sígueme',barra:'comenta',palabra:'guía'});
firma('@tu.usuario',{logo:'img/logo.png',desde:'guía>'});
```
- Zona segura en 1080×1920: x de 60 a 920, y de 260 a 1540. Lo de fuera lo tapa la interfaz de Instagram.
- El cierre es siempre uno: `comenta` + `firma`. Si no sabes su usuario, pregúntaselo; si no quiere ponerlo, quita `firma`.
  Con `comenta` en pantalla, apaga los subtítulos de ese tramo con `calla`: dirían lo mismo dos veces. La palabra del comentario, corta y fácil de escribir.
- `orden` es la pieza que mejor explica «lo pedí hablando»: se escribe al ritmo de la voz.
