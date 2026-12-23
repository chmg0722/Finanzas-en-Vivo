# Producción de videos

Cada temática tiene su carpeta en `tematicas/`:

- `tema.md`: público, tono, voz, colores e ideas
- `guiones/`: un archivo por video
- `recursos/`: fotos, logos, música y grabaciones
- `videos/`: videos terminados

Para una temática nueva, copiar `tematicas/_plantilla` con otro nombre.

Para crear un video a partir de un guion:

```bash
python3 herramientas/crear_video.py tematicas/futbol/guiones/001-final-cartagines.json
```

Los ganchos que usamos están en `tematicas/ganchos.md`.
