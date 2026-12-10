"""Compilación: IR -> archivo MIDI estándar (tipo 1).

Estructura del archivo:

    pista MIDI 0   "director": nombre (título), autor, tempo, compás y armadura
    pista MIDI 1.. una por pista de Compás: nombre, program_change y las notas

- La resolución del archivo es la de la IR (`config.ppq`, 480): los tiempos se copian
  tal cual, sin redondear.
- Cada pista de Compás tiene su propio canal; se salta el canal 10 (índice 9), que en
  General MIDI es percusión. Con más de 15 pistas los canales se comparten (advertencia).
- Si en una pista suenan a la vez dos notas de la misma altura, un solo canal MIDI no
  las distingue: la segunda vuelve a atacar la nota y el note_off se envía cuando
  termina la última (así ninguna nota queda colgada ni se corta antes de tiempo).
- En un mismo instante van primero los note_off y luego los note_on, para que dos
  notas iguales seguidas suenen como dos ataques.
- El fin de cada pista es su duración en la IR, incluidos los silencios finales.
"""
import io

import mido

from .diagnosticos import ADVERTENCIA, Diagnostico
from .teoria import INSTRUMENTO_POR_DEFECTO, INSTRUMENTOS, armadura, limitar_velocidad, normalizar

CANAL_PERCUSION = 9
CANALES = [c for c in range(16) if c != CANAL_PERCUSION]

_MAYORES = ["Cb", "Gb", "Db", "Ab", "Eb", "Bb", "F", "C",
            "G", "D", "A", "E", "B", "F#", "C#"]
_MENORES = ["Abm", "Ebm", "Bbm", "Fm", "Cm", "Gm", "Dm", "Am",
            "Em", "Bm", "F#m", "C#m", "G#m", "D#m", "A#m"]


def nombre_armadura(tonica, modo):
    """Nombre de tonalidad que usa mido en key_signature: ('re', 'menor') -> 'Dm'."""
    tabla = _MAYORES if modo == "mayor" else _MENORES
    return tabla[armadura(tonica, modo) + 7]


def programa(instrumento):
    """Programa General MIDI del instrumento; piano si no se conoce."""
    nombre = normalizar(instrumento or "")
    return INSTRUMENTOS.get(nombre, INSTRUMENTOS[INSTRUMENTO_POR_DEFECTO])[0]


def _con_deltas(eventos, fin, mensajes_iniciales=()):
    """eventos: (tick absoluto, orden, mensaje). Devuelve una MidiTrack con tiempos delta."""
    pista = mido.MidiTrack(mensajes_iniciales)
    ahora = 0
    for tick, _, mensaje in sorted(eventos, key=lambda e: (e[0], e[1])):
        pista.append(mensaje.copy(time=tick - ahora))
        ahora = tick
    pista.append(mido.MetaMessage("end_of_track", time=max(fin, ahora) - ahora))
    return pista


def _pista_director(config, fin):
    iniciales = []
    if config.titulo:
        iniciales.append(mido.MetaMessage("track_name", name=config.titulo))
    if config.autor:
        iniciales.append(mido.MetaMessage("text", text=f"Autor: {config.autor}"))
    numerador, denominador = config.compas
    tonica, modo = config.tonalidad
    iniciales += [
        mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(config.tempo)),
        mido.MetaMessage("time_signature", numerator=numerador, denominator=denominador),
        mido.MetaMessage("key_signature", key=nombre_armadura(tonica, modo)),
    ]
    return _con_deltas([], fin, iniciales)


def _eventos_de_notas(notas, canal):
    """Convierte las notas en note_on/note_off, resolviendo notas iguales superpuestas."""
    # Orden: en el mismo tick, primero los finales (0) y luego los ataques (1).
    crudos = []
    for nota in notas:
        if nota.duracion <= 0:
            continue
        crudos.append((nota.inicio, 1, nota.altura, limitar_velocidad(nota.velocidad)))
        crudos.append((nota.fin, 0, nota.altura, 0))
    crudos.sort(key=lambda e: (e[0], e[1], e[2]))

    sonando = {}      # altura -> cuántas notas de esa altura están sonando
    eventos = []
    for tick, es_ataque, altura, velocidad in crudos:
        activas = sonando.get(altura, 0)
        if es_ataque:
            if activas:   # misma altura ya sonando: se corta y se vuelve a atacar
                eventos.append((tick, 0, mido.Message(
                    "note_off", channel=canal, note=altura, velocity=0)))
            eventos.append((tick, 1, mido.Message(
                "note_on", channel=canal, note=altura, velocity=velocidad)))
            sonando[altura] = activas + 1
        else:
            sonando[altura] = activas - 1
            if activas == 1:
                eventos.append((tick, 0, mido.Message(
                    "note_off", channel=canal, note=altura, velocity=0)))
    return eventos


def _pista_de_notas(pista, canal):
    iniciales = [
        mido.MetaMessage("track_name", name=pista.nombre),
        mido.Message("program_change", channel=canal, program=programa(pista.instrumento)),
    ]
    fin = max([pista.duracion] + [n.fin for n in pista.notas])
    return _con_deltas(_eventos_de_notas(pista.notas, canal), fin, iniciales)


def a_midi(pieza):
    """IR -> (mido.MidiFile, diagnósticos)."""
    diagnosticos = []
    if len(pieza.pistas) > len(CANALES):
        diagnosticos.append(Diagnostico(
            ADVERTENCIA, f"la pieza tiene {len(pieza.pistas)} pistas y MIDI solo ofrece "
                         f"{len(CANALES)} canales melódicos: algunas pistas compartirán canal "
                         f"y sonarán con el mismo instrumento"))
    archivo = mido.MidiFile(type=1, ticks_per_beat=pieza.config.ppq)
    fin = max([pieza.duracion] + [n.fin for p in pieza.pistas for n in p.notas])
    archivo.tracks.append(_pista_director(pieza.config, fin))
    for i, pista in enumerate(pieza.pistas):
        archivo.tracks.append(_pista_de_notas(pista, CANALES[i % len(CANALES)]))
    return archivo, diagnosticos


def a_bytes(pieza):
    """IR -> (bytes del archivo .mid, diagnósticos). Para que el servidor lo descargue."""
    archivo, diagnosticos = a_midi(pieza)
    salida = io.BytesIO()
    archivo.save(file=salida)
    return salida.getvalue(), diagnosticos


def exportar(pieza, ruta):
    """Escribe la pieza en `ruta` como .mid. Devuelve los diagnósticos (advertencias)."""
    archivo, diagnosticos = a_midi(pieza)
    archivo.save(ruta)
    return diagnosticos
