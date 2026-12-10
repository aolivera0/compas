"""Pruebas de la exportación a MIDI (compas/midi_salida.py).

    python pruebas/probar_midi.py

Leen el MIDI generado con mido y lo comparan con la IR de la que salió.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import mido  # noqa: E402

from compas.diagnosticos import ADVERTENCIA  # noqa: E402
from compas.ir import Configuracion, Nota, Pieza, Pista  # noqa: E402
from compas.midi_salida import a_bytes, a_midi, exportar, nombre_armadura  # noqa: E402
from compas.procesar import procesar  # noqa: E402
from compas.teoria import armadura  # noqa: E402

PRUEBAS = []


def prueba(f):
    PRUEBAS.append(f)
    return f


def escala():
    return Pieza.desde_json(json.loads((RAIZ / "pruebas/datos/escala.json").read_text(encoding="utf-8")))


def con_absolutos(pista):
    """Mensajes de una MidiTrack con su tick absoluto."""
    ahora = 0
    for m in pista:
        ahora += m.time
        yield ahora, m


def notas_de(pista):
    """Empareja note_on/note_off -> [(inicio, duracion, altura, velocidad)] ordenadas."""
    abiertas, notas = {}, []
    for tick, m in con_absolutos(pista):
        if m.type == "note_on" and m.velocity > 0:
            assert m.note not in abiertas, f"note_on de {m.note} en {tick} sin cerrar la anterior"
            abiertas[m.note] = (tick, m.velocity)
        elif m.type in ("note_off", "note_on"):
            assert m.note in abiertas, f"note_off de {m.note} en {tick} sin note_on"
            inicio, velocidad = abiertas.pop(m.note)
            notas.append((inicio, tick - inicio, m.note, velocidad))
    assert not abiertas, f"notas colgadas: {abiertas}"
    return sorted(notas)


def metas(pista, tipo):
    return [m for m in pista if m.is_meta and m.type == tipo]


def mensajes(pista, tipo):
    return [m for m in pista if not m.is_meta and m.type == tipo]


def fin_de(pista):
    return sum(m.time for m in pista)


def pieza_de(codigo):
    pieza, diagnosticos = procesar(codigo)
    assert pieza is not None, [str(d) for d in diagnosticos]
    return pieza


def pista_unica(notas, duracion=None, instrumento="piano"):
    duracion = duracion if duracion is not None else max(n.fin for n in notas)
    return Pieza(Configuracion(), [Pista("a", instrumento, notas, duracion=duracion)])


# ───────────────────────── Estructura del archivo ─────────────────────────

@prueba
def tipo_resolucion_y_pistas():
    archivo, diagnosticos = a_midi(escala())
    assert not diagnosticos
    assert archivo.type == 1 and archivo.ticks_per_beat == 480
    assert len(archivo.tracks) == 3
    assert [metas(t, "track_name")[0].name for t in archivo.tracks] == ["Escala", "melodia", "bajo"]


@prueba
def pista_director():
    director = a_midi(escala())[0].tracks[0]
    assert metas(director, "set_tempo")[0].tempo == 500_000          # 120 negras por minuto
    ts = metas(director, "time_signature")[0]
    assert (ts.numerator, ts.denominator) == (4, 4)
    assert metas(director, "key_signature")[0].key == "C"
    assert not [m for m in director if not m.is_meta], "la pista director no lleva notas"


@prueba
def configuracion_completa():
    pieza = pieza_de('título "Vals" autor "Ana" tempo 90 compás 3/4 tonalidad re menor\n'
                     "pista a { re4 fa4 la4 | }")
    director = a_midi(pieza)[0].tracks[0]
    assert metas(director, "track_name")[0].name == "Vals"
    assert metas(director, "text")[0].text == "Autor: Ana"
    assert round(mido.tempo2bpm(metas(director, "set_tempo")[0].tempo)) == 90
    ts = metas(director, "time_signature")[0]
    assert (ts.numerator, ts.denominator) == (3, 4)
    assert metas(director, "key_signature")[0].key == "Dm"


@prueba
def compas_de_seis_octavos():
    pieza = pieza_de("compás 6/8 pista a { do4:corchea re4 mi4 fa4 sol4 la4 | }")
    ts = metas(a_midi(pieza)[0].tracks[0], "time_signature")[0]
    assert (ts.numerator, ts.denominator) == (6, 8)


# ───────────────────────── Notas ─────────────────────────

@prueba
def notas_iguales_a_la_ir():
    pieza = escala()
    archivo, _ = a_midi(pieza)
    for pista, pista_midi in zip(pieza.pistas, archivo.tracks[1:]):
        esperadas = sorted((n.inicio, n.duracion, n.altura, n.velocidad) for n in pista.notas)
        assert notas_de(pista_midi) == esperadas, pista.nombre


@prueba
def ejemplos_conservan_todas_las_notas():
    for ruta in sorted((RAIZ / "ejemplos").glob("*.cps")):
        pieza = pieza_de(ruta.read_text(encoding="utf-8"))
        archivo, diagnosticos = a_midi(pieza)
        assert not diagnosticos, ruta.name
        for pista, pista_midi in zip(pieza.pistas, archivo.tracks[1:]):
            esperadas = sorted((n.inicio, n.duracion, n.altura, n.velocidad) for n in pista.notas)
            assert notas_de(pista_midi) == esperadas, f"{ruta.name}: {pista.nombre}"


@prueba
def notas_repetidas_se_atacan_dos_veces():
    pista = a_midi(pieza_de("pista a { do4 do4 }"))[0].tracks[1]
    eventos = [(t, m.type) for t, m in con_absolutos(pista) if m.type.startswith("note")]
    assert eventos == [(0, "note_on"), (480, "note_off"), (480, "note_on"), (960, "note_off")]


@prueba
def misma_altura_superpuesta_no_queda_colgada():
    # Dos notas de la misma altura que se pisan (posible desde el piano roll).
    pieza = pista_unica([Nota(0, 960, 60), Nota(480, 240, 60)])
    eventos = [(t, m.type) for t, m in con_absolutos(a_midi(pieza)[0].tracks[1])
               if m.type.startswith("note")]
    assert eventos == [(0, "note_on"), (480, "note_off"), (480, "note_on"), (960, "note_off")]


@prueba
def acorde_y_silencio():
    # El silencio y do5 heredan la blanca del acorde.
    pista = a_midi(pieza_de("pista a { [do4 mi4 sol4]:blanca silencio do5 }"))[0].tracks[1]
    assert notas_de(pista) == [(0, 960, 60, 80), (0, 960, 64, 80), (0, 960, 67, 80),
                               (1920, 960, 72, 80)]


@prueba
def velocidades_se_limitan():
    pieza = pista_unica([Nota(0, 480, 60, 0), Nota(480, 480, 62, 200)])
    assert [n[3] for n in notas_de(a_midi(pieza)[0].tracks[1])] == [1, 127]


@prueba
def nota_sin_duracion_se_omite():
    pieza = pista_unica([Nota(0, 0, 60), Nota(0, 480, 62)], duracion=480)
    assert [n[2] for n in notas_de(a_midi(pieza)[0].tracks[1])] == [62]


@prueba
def silencio_final_alarga_la_pista():
    # En b el silencio hereda la redonda: la pista dura dos compases.
    archivo, _ = a_midi(pieza_de("pista a { do4 silencio:blanca } pista b { do3:redonda silencio }"))
    assert fin_de(archivo.tracks[1]) == 1440
    assert fin_de(archivo.tracks[2]) == 3840
    assert fin_de(archivo.tracks[0]) == 3840        # el director dura lo que la pieza


# ───────────────────────── Instrumentos y canales ─────────────────────────

@prueba
def instrumento_y_canal_por_pista():
    pieza = pieza_de("pista a (flauta) { do5 } pista b (contrabajo) { do2 } pista c (violín) { do5 }")
    archivo, _ = a_midi(pieza)
    cambios = [mensajes(t, "program_change")[0] for t in archivo.tracks[1:]]
    assert [(c.channel, c.program) for c in cambios] == [(0, 73), (1, 43), (2, 40)]
    for t, c in zip(archivo.tracks[1:], cambios):
        assert {m.channel for m in mensajes(t, "note_on")} == {c.channel}


@prueba
def instrumento_desconocido_es_piano():
    pieza = pista_unica([Nota(0, 480, 60)], instrumento="theremin")
    assert mensajes(a_midi(pieza)[0].tracks[1], "program_change")[0].program == 0


@prueba
def se_salta_el_canal_de_percusion():
    codigo = " ".join(f"pista p{i} {{ do4 }}" for i in range(11))
    archivo, diagnosticos = a_midi(pieza_de(codigo))
    canales = [mensajes(t, "program_change")[0].channel for t in archivo.tracks[1:]]
    assert canales == [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11] and not diagnosticos


@prueba
def mas_de_quince_pistas_advierte():
    codigo = " ".join(f"pista p{i} {{ do4 }}" for i in range(17))
    archivo, diagnosticos = a_midi(pieza_de(codigo))
    assert len(archivo.tracks) == 18
    assert [d.tipo for d in diagnosticos] == [ADVERTENCIA] and "17 pistas" in diagnosticos[0].mensaje
    assert all(mensajes(t, "program_change")[0].channel != 9 for t in archivo.tracks[1:])


# ───────────────────────── Armaduras ─────────────────────────

@prueba
def armaduras():
    casos = {
        ("do", "mayor"): (0, "C"), ("sol", "mayor"): (1, "G"), ("fa", "mayor"): (-1, "F"),
        ("sib", "mayor"): (-2, "Bb"), ("fa#", "mayor"): (6, "F#"), ("solb", "mayor"): (-6, "Gb"),
        ("do#", "mayor"): (7, "C#"), ("dob", "mayor"): (-7, "Cb"), ("re#", "mayor"): (-3, "Eb"),
        ("la", "menor"): (0, "Am"), ("mi", "menor"): (1, "Em"), ("re", "menor"): (-1, "Dm"),
        ("do", "menor"): (-3, "Cm"), ("sol#", "menor"): (5, "G#m"), ("mib", "menor"): (-6, "Ebm"),
        ("lab", "menor"): (-7, "Abm"), ("la#", "menor"): (7, "A#m"),
    }
    for (tonica, modo), (alteraciones, nombre) in casos.items():
        assert armadura(tonica, modo) == alteraciones, f"{tonica} {modo}: {armadura(tonica, modo)}"
        assert nombre_armadura(tonica, modo) == nombre, f"{tonica} {modo}"


# ───────────────────────── Archivo y línea de comandos ─────────────────────────

@prueba
def guardar_y_volver_a_leer():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "escala.mid"
        assert exportar(escala(), ruta) == []
        leido = mido.MidiFile(ruta)
        assert len(leido.tracks) == 3 and leido.ticks_per_beat == 480
        assert abs(leido.length - 8.0) < 1e-9            # 4 compases de 4/4 a 120
        assert notas_de(leido.tracks[2])[0] == (0, 1920, 48, 49)


@prueba
def bytes_para_el_servidor():
    datos, diagnosticos = a_bytes(escala())
    assert datos.startswith(b"MThd") and not diagnosticos


@prueba
def comando_compilar():
    python = RAIZ / ".venv/bin/python"
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "salida.mid"
        r = subprocess.run([str(python if python.exists() else sys.executable), "-m", "compas",
                            "compilar", "pruebas/datos/escala.cps", "-o", str(ruta)],
                           cwd=RAIZ, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        assert "2 pista(s), 24 notas" in r.stdout
        assert len(mido.MidiFile(ruta).tracks) == 3


@prueba
def compilar_con_errores_no_escribe():
    python = RAIZ / ".venv/bin/python"
    with tempfile.TemporaryDirectory() as carpeta:
        fuente = Path(carpeta) / "malo.cps"
        fuente.write_text("pista a { do4 | }", encoding="utf-8")
        r = subprocess.run([str(python if python.exists() else sys.executable), "-m", "compas",
                            "compilar", str(fuente)], cwd=RAIZ, capture_output=True, text=True)
        assert r.returncode == 1 and "[error]" in r.stderr
        assert not (Path(carpeta) / "malo.mid").exists()


def main():
    fallas = 0
    for f in PRUEBAS:
        try:
            f()
            print(f"ok    {f.__name__}")
        except AssertionError as e:
            fallas += 1
            print(f"FALLA {f.__name__}: {e}")
    print(f"\n{'todas las pruebas pasaron' if not fallas else f'{fallas} prueba(s) fallaron'}")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
