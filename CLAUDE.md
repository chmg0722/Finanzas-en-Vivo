# Reglas del proyecto

## Videos de la mascota (`mascota3d/`)
- Regla del usuario: cada video terminado se pasa a ChatGPT para que lo revise.
  1. Generar el paquete: `python3 mascota3d/revision.py VIDEO.mp4 "guion"` (hoja de cuadros y mensaje en `mascota3d/revision/`).
  2. Si hay acceso a la API de OpenAI, enviarle el mensaje y la hoja, y mostrar la respuesta. Si no hay acceso, entregar los dos archivos al usuario para que los pegue en ChatGPT, y decir claramente que la revisión está pendiente.
  3. Las observaciones de ChatGPT son sugerencias: comprobar los datos técnicos antes de aplicarlas y resumir qué se cambió y qué no.
- Enviar solo el video, los cuadros y el guion, nunca datos personales.
- Usar siempre el logo nuevo (`mascota3d/logo-nuevo/`).
