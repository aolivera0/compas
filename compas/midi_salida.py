"""Compilación: IR -> archivo MIDI (tipo 1, una pista MIDI por pista de Compás).

PENDIENTE. Pista 0 con set_tempo, time_signature y key_signature; luego por cada
pista: program_change (teoria.INSTRUMENTOS) y note_on/note_off con tiempos delta.
"""


def exportar(pieza, ruta):
    raise NotImplementedError("exportación a MIDI")
