"""Servidor web (Flask) para el editor con piano roll.

PENDIENTE. Rutas previstas (formato en docs/formato_json.md):
- GET  /            -> web/index.html
- POST /compilar    {codigo}         -> {config, pistas, diagnosticos}
- POST /generar     {config, pistas} -> {codigo}
- POST /importar    archivo .mid     -> {codigo, config, pistas, diagnosticos}
- POST /exportar    {codigo}         -> archivo .mid
"""
