"""Análisis semántico de una pieza ya construida.

PENDIENTE. Diagnósticos previstos:
- error: barra '|' que no cae al inicio de un compás (compás incompleto o desbordado).
- error: intensidad @0 o mayor que 127.
- advertencia: nota fuera del registro del instrumento (teoria.INSTRUMENTOS).
- advertencia: pistas de duración distinta.
- advertencia: crescendo hacia una dinámica más suave (o diminuendo hacia una más fuerte).
- info: notas fuera de la tonalidad, patrones definidos y no usados,
  dinámica repetida sin cambio, instrumento desconocido (se usa piano).
"""


def analizar(pieza):
    """Pieza -> lista de Diagnostico."""
    raise NotImplementedError("analizador semántico")
