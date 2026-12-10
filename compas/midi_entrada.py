"""Descompilación: archivo MIDI -> IR.

PENDIENTE. Leer con mido, emparejar note_on/note_off (note_on con velocidad 0
también es note_off), convertir los ticks del archivo al PPQ de Compás, cuantizar
a semicorcheas, leer tempo, métrica, tonalidad (o estimarla con
Krumhansl-Schmuckler) e instrumento (teoria.instrumento_por_programa).
Ignorar el canal 10 (percusión) con una advertencia.
"""


def importar(ruta):
    """Ruta .mid -> (Pieza, diagnosticos)."""
    raise NotImplementedError("importación de MIDI")
