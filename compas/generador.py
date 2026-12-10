"""Generador de código: IR -> texto Compás (lo usan el importador y el piano roll).

PENDIENTE. Pasos:
- Partir cada pista en compases; las notas que cruzan la barra se parten y se ligan.
- Agrupar notas con el mismo inicio y duración en acordes; rellenar huecos con silencios.
- Duraciones -> figuras con puntillo y ligaduras.
- Nombres de nota según la tonalidad (teoria.usa_bemoles).
- Intensidades: `dinamica` por mediana de compás, crescendo/diminuendo, acentos y @n
  (modo legible o exacto).
- Omitir la duración cuando es igual a la anterior.
- Opcional: detectar compases repetidos y convertirlos en patrones.
"""


def generar(pieza, detectar_patrones=False, intensidad="legible"):
    """Pieza -> código Compás (str)."""
    raise NotImplementedError("generador de código Compás")
