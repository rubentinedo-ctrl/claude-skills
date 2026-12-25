# Viaje (cambiar el lugar)
**Se pide así:** «Llévame a la playa.» · «Ahora ponme en mi oficina» (con su foto).
```js
lugar('playa',{desde:'playa',hasta:'ahora'});   // 'ahora' es un ejemplo: elige la palabra que lo deje entre 1,5 y 4 s
lugar({img:'img/oficina.jpg',luz:'natural',entra:'pixeles'},{desde:'oficina',hasta:'ahora'});
```
| Lugar | Luz | Cómo entra |
|---|---|---|
| `ciudad` | noche | cuadros |
| `playa` | cálida | ola |
| `nieve` | fría | ventisca |
| `mar` | bajo el agua, con reflejos en la cara | sube el agua |
| `planeta` | neón de dos colores | portal |
| `videojuego` | píxeles (ver su ficha) | cuadros |

Con foto propia: `luz` = natural, noche, calida, fria, agua, neon o pixel · `aire` = sol, nieve, burbujas, polvo o nada ·
`entra` = pixeles, ola, ventisca, agua, portal o corte · `zoom:[1,1.08]`.
**Tiene que:** ir en plano `'cerca'`; cada lugar, 1,5–4 s; y la luz, parecida a la del sitio.
**No puede:** ir en plano `'abierto'` (el motor avisa): si hay una mesa delante se vería cortada. Tampoco hacer pasar por real un viaje que no existió.
Los seis fondos están dibujados por código para esta skill: se pueden usar en vídeos comerciales.
