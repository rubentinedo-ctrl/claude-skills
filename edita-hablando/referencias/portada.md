# Portada de revista
**Se pide así:** «Hazme la portada de una revista.»
```js
portada('CLAUDE',{desde:0,frases:[['ya no espera','espera'],['tu mensaje','mensaje']],hasta:'ahora'});
```
`frases` = [texto, palabra en la que se pega]. Opcionales: `arriba:'Edición especial'`, `num:'N.º 1'`.
Sale recortado en papel, en blanco y negro con trama de puntos, y se mueve a saltos como hecho a mano. Se va pasando la página.
**Tiene que:** ir al principio (es la mejor portada para el perfil) con `primero(<segundo sonriendo>)`; máximo tres frases.
**No puede:** llamarse como una revista de verdad ni imitar su cabecera.
