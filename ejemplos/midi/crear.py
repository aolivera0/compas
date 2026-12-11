"""Crea los dos MIDI de ejemplo de esta carpeta.

Las obras son de dominio público y la secuencia MIDI la escribimos nosotros nota a nota
con mido, no con Compás. Así la importación se prueba con archivos que Compás no produjo
y que tienen lo que suelen tener los MIDI de afuera:

    minueto_en_sol.mid  Minueto en sol mayor (BWV Anh. 114, atribuido a Christian Petzold),
                        16 compases. Tipo 1, 96 ticks por negra, una pista por mano con
                        nombres con espacios y mayúsculas, armadura de sol mayor,
                        note_off explícitos, dos intensidades (piano y luego forte).
    greensleeves.mid    Greensleeves (tradicional inglesa), 16 compases con anacrusa.
                        Tipo 0 (todos los canales en una sola pista), 480 ticks por negra,
                        sin armadura (la tonalidad se estima), tocado "a mano": inicios
                        corridos unos ticks, notas un poco más cortas, velocidades
                        variadas, note_on con velocidad 0 como final de nota, y una pista
                        de percusión (canal 10) que Compás no importa.

Uso:  .venv/bin/python ejemplos/midi/crear.py
"""

import random
from pathlib import Path

import mido

AQUI = Path(__file__).resolve().parent
NOMBRES = {"do": 0, "re": 2, "mi": 4, "fa": 5, "sol": 7, "la": 9, "si": 11}


def altura(nombre):
    """'fa#4' -> 66."""
    letras = nombre.rstrip("0123456789")
    octava = int(nombre[len(letras):])
    alteracion = 1 if letras.endswith("#") else 0
    return 12 * (octava + 1) + NOMBRES[letras.rstrip("#")] + alteracion


def leer(texto, ppq):
    """'re5:4 sol4:2 ...' (duración en corcheas) -> [(inicio, duracion, altura | None)].

    Una nota puede ser un acorde 'sol3+si3'; '-' es silencio.
    """
    tiempo, notas = 0, []
    for token in texto.split():
        nombre, corcheas = token.split(":")
        dur = int(corcheas) * ppq // 2
        for parte in nombre.split("+"):
            if parte != "-":
                notas.append((tiempo, dur, altura(parte)))
        tiempo += dur
    return notas


# ─────────────────────────── Minueto en sol ───────────────────────────

MINUETO_DERECHA = """
re5:2 sol4:1 la4:1 si4:1 do5:1   re5:2 sol4:2 sol4:2
mi5:2 do5:1 re5:1 mi5:1 fa#5:1   sol5:2 sol4:2 sol4:2
do5:2 re5:1 do5:1 si4:1 la4:1    si4:2 do5:1 si4:1 la4:1 sol4:1
fa#4:2 sol4:1 la4:1 si4:1 sol4:1 la4:6
re5:2 sol4:1 la4:1 si4:1 do5:1   re5:2 sol4:2 sol4:2
mi5:2 do5:1 re5:1 mi5:1 fa#5:1   sol5:2 sol4:2 sol4:2
do5:2 re5:1 do5:1 si4:1 la4:1    si4:2 do5:1 si4:1 la4:1 sol4:1
la4:2 si4:1 la4:1 sol4:1 fa#4:1  sol4:6
"""

# Acompañamiento sencillo (arreglo nuestro) sobre la armonía del original.
MINUETO_IZQUIERDA = """
sol3+si3:4 la3:2   si3:6   do4:6   si3:6
la3:6   sol3:6   re4:4 si3:2   re3:2 fa#3:2 la3:2
sol3+si3:4 la3:2   si3:6   do4:6   si3:6
la3:6   sol3:6   re3:4 fa#3:2   sol2+sol3:6
"""


def minueto():
    ppq = 96
    archivo = mido.MidiFile(type=1, ticks_per_beat=ppq)
    director = mido.MidiTrack([
        mido.MetaMessage("track_name", name="Minuet in G", time=0),
        mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(112), time=0),
        mido.MetaMessage("time_signature", numerator=3, denominator=4, time=0),
        mido.MetaMessage("key_signature", key="G", time=0),
    ])
    archivo.tracks.append(director)
    mitad = 8 * 3 * ppq                                   # piano y luego forte
    for canal, (nombre, texto, (suave, fuerte)) in enumerate([
        ("Mano Derecha", MINUETO_DERECHA, (64, 88)),
        ("Mano Izquierda", MINUETO_IZQUIERDA, (52, 72)),
    ]):
        eventos = []
        for inicio, dur, alt in leer(texto, ppq):
            vel = suave if inicio < mitad else fuerte
            eventos.append((inicio + dur, 0, mido.Message("note_off", channel=canal, note=alt, velocity=64)))
            eventos.append((inicio, 1, mido.Message("note_on", channel=canal, note=alt, velocity=vel)))
        archivo.tracks.append(pista(nombre, canal, 0, eventos))
    archivo.save(AQUI / "minueto_en_sol.mid")


# ─────────────────────────── Greensleeves ───────────────────────────

# Anacrusa: el primer compás tiene dos tiempos de silencio.
GREENSLEEVES_MELODIA = """
-:4 la4:2
do5:4 re5:2   mi5:3 fa5:1 mi5:2   re5:4 si4:2   sol4:3 la4:1 si4:2
do5:4 la4:2   la4:3 sol#4:1 la4:2   si4:4 sol#4:2   mi4:4 la4:2
do5:4 re5:2   mi5:3 fa5:1 mi5:2   re5:4 si4:2   sol4:3 la4:1 si4:2
do5:3 si4:1 la4:2   sol#4:3 fa#4:1 sol#4:2   la4:6
"""

ACORDES = {
    "lam": ("la2", "la3+do4+mi4"), "do": ("do3", "sol3+do4+mi4"), "sol": ("sol2", "sol3+si3+re4"),
    "mim": ("mi2", "sol3+si3+mi4"), "fa": ("fa2", "la3+do4+fa4"), "mi": ("mi2", "sol#3+si3+mi4"),
}
GREENSLEEVES_ARMONIA = "lam do sol mim lam fa mi mi lam do sol mim lam mi lam".split()


def greensleeves():
    ppq = 480
    compas = 3 * ppq
    azar = random.Random(1611)                          # siempre el mismo archivo
    eventos = []

    def tocar(canal, notas, velocidad, variacion):
        for inicio, dur, alt in notas:
            # Tocado a mano: corre el inicio unos ticks y suelta la nota un poco antes.
            inicio = max(0, inicio + azar.randint(-12, 12))
            fin = inicio + dur - azar.randint(24, 40)   # nunca pisa la nota siguiente
            vel = max(1, min(127, velocidad(inicio) + azar.randint(-variacion, variacion)))
            eventos.append((fin, 0, mido.Message("note_on", channel=canal, note=alt, velocity=0)))
            eventos.append((inicio, 1, mido.Message("note_on", channel=canal, note=alt, velocity=vel)))

    segunda_mitad = 9 * compas
    tocar(0, leer(GREENSLEEVES_MELODIA, ppq), lambda t: 80 if t < segunda_mitad else 96, 5)

    acompanamiento = []
    for c, acorde in enumerate(GREENSLEEVES_ARMONIA, start=1):
        bajo, triada = ACORDES[acorde]
        acompanamiento += [(c * compas + i, d, a) for i, d, a in leer(f"{bajo}:2 {triada}:2 {triada}:2", ppq)]
    tocar(1, acompanamiento, lambda t: 64, 4)

    pandereta = [(c * compas + b * ppq, ppq // 2, 42) for c in range(1, 16) for b in range(3)]
    tocar(9, pandereta, lambda t: 50 if t % compas == 0 else 34, 3)

    principio = [
        mido.MetaMessage("track_name", name="Greensleeves", time=0),
        mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(84), time=0),
        mido.MetaMessage("time_signature", numerator=3, denominator=4, time=0),
        mido.Message("program_change", channel=0, program=73, time=0),     # flauta
        mido.Message("program_change", channel=1, program=24, time=0),     # guitarra
    ]
    archivo = mido.MidiFile(type=0, ticks_per_beat=ppq)
    archivo.tracks.append(pista(None, None, None, eventos, principio))
    archivo.save(AQUI / "greensleeves.mid")


# ─────────────────────────── Común ───────────────────────────

def pista(nombre, canal, programa, eventos, principio=None):
    """Eventos (tick absoluto, orden, mensaje) -> MidiTrack con tiempos relativos.

    En el mismo tick, los finales de nota (orden 0) van antes que los inicios (orden 1).
    """
    track = mido.MidiTrack(principio or [])
    if nombre is not None:
        track.append(mido.MetaMessage("track_name", name=nombre, time=0))
    if programa is not None:
        track.append(mido.Message("program_change", channel=canal, program=programa, time=0))
    ahora = 0
    for tick, _, mensaje in sorted(eventos, key=lambda e: (e[0], e[1])):
        track.append(mensaje.copy(time=tick - ahora))
        ahora = tick
    track.append(mido.MetaMessage("end_of_track", time=0))
    return track


if __name__ == "__main__":
    minueto()
    greensleeves()
    for nombre in ("minueto_en_sol.mid", "greensleeves.mid"):
        print(f"{nombre}: {mido.MidiFile(AQUI / nombre).length:.1f} s")
