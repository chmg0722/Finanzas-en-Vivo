# Reglas del proyecto

## Videos de la mascota (`mascota3d/`)
- Regla del usuario: cada video terminado se pasa a ChatGPT para que lo revise.
  1. Generar el paquete: `python3 mascota3d/revision.py VIDEO.mp4 "guion"` (hoja de cuadros y mensaje en `mascota3d/revision/`).
  2. Si hay acceso a la API de OpenAI, enviarle el mensaje y la hoja, y mostrar la respuesta. Si no hay acceso, entregar los dos archivos al usuario para que los pegue en ChatGPT, y decir claramente que la revisión está pendiente.
  3. Las observaciones de ChatGPT son sugerencias: comprobar los datos técnicos antes de aplicarlas y resumir qué se cambió y qué no.
- Enviar solo el video, los cuadros y el guion, nunca datos personales.
- Usar siempre el logo nuevo (`mascota3d/logo-nuevo/`).

## Colores de la marca
- Regla del usuario: usar la paleta oficial en todo (imágenes, videos, portadas, perfiles y PDF). Los valores están en `mascota3d/paleta.py` y la lámina en `mascota3d/logo-nuevo/PALETA.png`.
  - Principales: rojo MG #BB0101, negro #14161A, blanco #FFFFFF.
  - Apoyo: rojo oscuro #880000, acero #646567, gris #D1D1D1, gris claro #EBEBEB.
  - Verde #2E7D52 solo para marcar lo correcto en las trivias.
- La letra roja sobre fondo oscuro no se lee: la palabra importante va en blanco dentro de un bloque rojo.
- La madera, el cielo, las plantas y las puntas pintadas de la norma F1554 (azul 36, amarillo 55, rojo 105) conservan su color real.
