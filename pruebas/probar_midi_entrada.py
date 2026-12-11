"""Pruebas de la importación de MIDI (compas/midi_entrada.py).

    python pruebas/probar_midi_entrada.py

Arman archivos MIDI con mido, los importan y revisan la IR resultante. También
comprueban la ida y vuelta .cps -> IR -> .mid -> IR con los ejemplos.
"""
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import mido  # noqa: E402

from compas.diagnosticos import ADVERTENCIA, ERROR, INFO  # noqa: E402
from compas.midi_entrada import (desde_bytes, desde_midi, estimar_tonalidad,  # noqa: E402
                                 nombre_de_tonica, tonalidad_de_armadura)
from compas.midi_salida import a_bytes, a_midi  # noqa: E402
from compas.ir import Nota  # noqa: E402
from compas.procesar import procesar  # noqa: E402
from compas.sintaxis import es_nombre_valido, nombre_valido  # noqa: E402

PRUEBAS = []


def prueba(f):
    PRUEBAS.append(f)
    return f


def M(tipo, **campos):
    return mido.Message(tipo, **campos)


def Meta(tipo, **campos):
    return mido.MetaMessage(tipo, **campos)


def archivo(*pistas, tpb=480, tipo=1):
    """Cada pista es una lista de (tick absoluto, mensaje)."""
    midi = mido.MidiFile(type=tipo, ticks_per_beat=tpb)
    for eventos in pistas:
        pista, ahora = mido.MidiTrack(), 0
        for tick, m in sorted(eventos, key=lambda e: e[0]):
            pista.append(m.copy(time=tick - ahora))
            ahora = tick
        midi.tracks.append(pista)
    return midi


def nota(inicio, fin, altura=60, velocidad=80, canal=0):
    return [(inicio, M("note_on", note=altura, velocity=velocidad, channel=canal)),
            (fin, M("note_off", note=altura, velocity=0, channel=canal))]


def melodia(alturas, figura=480, canal=0):
    eventos = []
    for i, a in enumerate(alturas):
        eventos += nota(i * figura, (i + 1) * figura, a, canal=canal)
    return eventos


def importar(*pistas, **opciones):
    pieza, diagnosticos = desde_midi(archivo(*pistas, **opciones))
    assert pieza is not None, [str(d) for d in diagnosticos]
    return pieza, diagnosticos


def tuplas(pista):
    return [(n.inicio, n.duracion, n.altura, n.velocidad) for n in pista.notas]


def de_tipo(diagnosticos, tipo):
    return [d.mensaje for d in diagnosticos if d.tipo == tipo]


# ───────────────────────── Ida y vuelta ─────────────────────────

@prueba
def ida_y_vuelta_de_los_ejemplos():
    rutas = sorted((RAIZ / "ejemplos").glob("*.cps")) + [RAIZ / "pruebas/datos/escala.cps"]
    for ruta in rutas:
        original, _ = procesar(ruta.read_text(encoding="utf-8"))
        datos, _ = a_bytes(original)
        importada, diagnosticos = desde_bytes(datos)
        assert not diagnosticos, f"{ruta.name}: {[str(d) for d in diagnosticos]}"
        a, b = original.config, importada.config
        assert (a.titulo, a.autor, a.tempo, a.compas, a.tonalidad) == \
               (b.titulo, b.autor, b.tempo, b.compas, b.tonalidad), ruta.name
        assert [(p.nombre, p.instrumento) for p in original.pistas] == \
               [(p.nombre, p.instrumento) for p in importada.pistas], ruta.name
        for p, q in zip(original.pistas, importada.pistas):
            assert sorted(tuplas(p)) == tuplas(q), f"{ruta.name}: {p.nombre}"


@prueba
def ida_y_vuelta_con_tonalidad_y_metrica():
    original, _ = procesar('compás 3/4 tonalidad sib menor tempo 72 autor "Ana"\n'
                           "pista voz (violín) { sib4:blanca. | reb5 do5 sib4 | }")
    importada, _ = desde_midi(a_midi(original)[0])
    c = importada.config
    assert (c.compas, c.tonalidad, c.tempo, c.autor) == ((3, 4), ("sib", "menor"), 72, "Ana")
    assert importada.pistas[0].instrumento == "violin"


# ───────────────────────── Tiempos ─────────────────────────

@prueba
def otra_resolucion_se_convierte():
    pieza, d = importar(nota(96, 144), tpb=96)              # negra = 96 ticks
    assert tuplas(pieza.pistas[0]) == [(480, 240, 60, 80)]
    assert not any("rejilla" in m for m in de_tipo(d, INFO))   # conversión exacta


@prueba
def se_cuantiza_a_semicorcheas():
    pieza, d = importar(nota(130, 230, 60) + nota(480, 950, 62))
    assert tuplas(pieza.pistas[0]) == [(120, 120, 60, 80), (480, 480, 62, 80)]
    assert ("2 nota(s) se ajustaron a la rejilla de semicorchea, la figura más corta de "
            "Compás") in de_tipo(d, INFO)


@prueba
def nota_muy_corta_dura_una_semicorchea():
    pieza, _ = importar(nota(0, 10))
    assert tuplas(pieza.pistas[0]) == [(0, 120, 60, 80)]


@prueba
def pistas_terminan_en_compas_completo():
    pieza, _ = importar(melodia([60, 62]), melodia([48] * 5))
    assert [p.duracion for p in pieza.pistas] == [3840, 3840]   # 5 negras -> 2 compases de 4/4


# ───────────────────────── Notas ─────────────────────────

@prueba
def note_on_con_velocidad_cero_cierra():
    pieza, _ = importar([(0, M("note_on", note=64, velocity=90)),
                         (480, M("note_on", note=64, velocity=0))])
    assert tuplas(pieza.pistas[0]) == [(0, 480, 64, 90)]


@prueba
def nuevo_ataque_de_la_misma_nota():
    pieza, _ = importar([(0, M("note_on", note=60, velocity=70)),
                         (480, M("note_on", note=60, velocity=90)),
                         (960, M("note_off", note=60))])
    assert tuplas(pieza.pistas[0]) == [(0, 480, 60, 70), (480, 480, 60, 90)]


@prueba
def nota_sin_note_off():
    pieza, d = importar([(0, M("note_on", note=60, velocity=80)),
                         (960, Meta("end_of_track"))])
    assert tuplas(pieza.pistas[0]) == [(0, 960, 60, 80)]
    assert de_tipo(d, ADVERTENCIA) == ["1 nota(s) sin note_off: terminan donde termina su pista"]


@prueba
def acordes_se_conservan():
    eventos = nota(0, 960, 60) + nota(0, 960, 64) + nota(0, 960, 67)
    pieza, _ = importar(eventos)
    assert [n.altura for n in pieza.pistas[0].notas] == [60, 64, 67]


@prueba
def percusion_se_ignora():
    pieza, d = importar(melodia([60, 62]) + nota(0, 120, 36, canal=9) + nota(480, 600, 38, canal=9))
    assert len(pieza.pistas) == 1 and len(pieza.pistas[0].notas) == 2
    assert de_tipo(d, ADVERTENCIA) == ["se ignoraron 2 nota(s) de percusión (canal 10): "
                                       "Compás no tiene batería"]


# ───────────────────────── MIDI de ejemplo (ejemplos/midi/) ─────────────────────────

def _crear():
    """El script que escribió los MIDI de ejemplo: de ahí salen las notas esperadas."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("crear", RAIZ / "ejemplos/midi/crear.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _sin_velocidad(notas):
    return sorted((inicio, dur, alt) for inicio, dur, alt, *_ in notas)


def _ida_y_vuelta_por_codigo(pieza):
    """El código generado compila sin errores y da las mismas notas."""
    from compas.generador import generar
    otra, diagnosticos = procesar(generar(pieza, detectar_patrones=True, intensidad="exacta"))
    assert otra is not None and not de_tipo(diagnosticos, ERROR), [str(d) for d in diagnosticos]
    for p, q in zip(pieza.pistas, otra.pistas):
        assert sorted(tuplas(p)) == sorted(tuplas(q)), p.nombre


@prueba
def ejemplo_minueto_tipo_1():
    crear = _crear()
    pieza, d = desde_midi(mido.MidiFile(RAIZ / "ejemplos/midi/minueto_en_sol.mid"))
    assert pieza is not None and not de_tipo(d, ERROR) and not de_tipo(d, ADVERTENCIA), \
        [str(x) for x in d]
    c = pieza.config
    assert (c.titulo, c.tempo, c.compas, c.tonalidad, c.ppq) == \
           ("Minuet in G", 112, (3, 4), ("sol", "mayor"), 480), c
    assert [(p.nombre, p.instrumento) for p in pieza.pistas] == \
           [("mano_derecha", "piano"), ("mano_izquierda", "piano")]
    # 96 ticks por negra pasan a 480 sin perder nada.
    for pista, texto in zip(pieza.pistas, (crear.MINUETO_DERECHA, crear.MINUETO_IZQUIERDA)):
        assert _sin_velocidad(tuplas(pista)) == _sin_velocidad(crear.leer(texto, 480)), pista.nombre
    _ida_y_vuelta_por_codigo(pieza)


@prueba
def ejemplo_greensleeves_tipo_0_tocado_a_mano():
    crear = _crear()
    pieza, d = desde_midi(mido.MidiFile(RAIZ / "ejemplos/midi/greensleeves.mid"))
    assert pieza is not None and not de_tipo(d, ERROR), [str(x) for x in d]
    assert de_tipo(d, ADVERTENCIA) == ["se ignoraron 45 nota(s) de percusión (canal 10): "
                                       "Compás no tiene batería"]
    assert "el archivo no indica la tonalidad; por las notas parece la menor" in de_tipo(d, INFO)
    c = pieza.config
    assert (c.titulo, c.tempo, c.compas, c.tonalidad) == ("Greensleeves", 84, (3, 4), ("la", "menor"))
    assert [(p.nombre, p.instrumento) for p in pieza.pistas] == \
           [("flauta", "flauta"), ("guitarra", "guitarra")]
    # Al cuantizar, lo tocado "a mano" vuelve a ser exactamente la partitura.
    assert _sin_velocidad(tuplas(pieza.pistas[0])) == \
           _sin_velocidad(crear.leer(crear.GREENSLEEVES_MELODIA, 480))
    assert len(pieza.pistas[1].notas) == 15 * 7
    _ida_y_vuelta_por_codigo(pieza)


# ───────────────────────── Pistas e instrumentos ─────────────────────────

@prueba
def tipo_0_con_varios_canales():
    eventos = [(0, Meta("track_name", name="Mi canción")),
               (0, M("program_change", channel=0, program=73)),
               (0, M("program_change", channel=1, program=43))]
    eventos += melodia([72, 74], canal=0) + melodia([36, 31], canal=1)
    pieza, d = importar(eventos, tipo=0)
    assert pieza.config.titulo == "Mi canción"
    assert [(p.nombre, p.instrumento) for p in pieza.pistas] == [("flauta", "flauta"),
                                                                 ("contrabajo", "contrabajo")]
    assert not de_tipo(d, ADVERTENCIA) and not de_tipo(d, ERROR)


@prueba
def programa_en_la_pista_director():
    director = [(0, Meta("track_name", name="Título")), (0, M("program_change", program=40))]
    voz = [(0, Meta("track_name", name="Primer violín"))] + melodia([67, 69])
    pieza, _ = importar(director, voz)
    assert (pieza.config.titulo, pieza.pistas[0].nombre, pieza.pistas[0].instrumento) == \
           ("Título", "primer_violín", "violin")


@prueba
def programa_sin_instrumento_propio():
    pieza, d = importar([(0, M("program_change", program=48))] + melodia([60]))
    assert pieza.pistas[0].instrumento == "violin"
    assert de_tipo(d, INFO)[0] == ("el programa General MIDI 48 no tiene instrumento propio en "
                                   "Compás; se usa violin")


@prueba
def cambio_de_instrumento_usa_el_primero():
    eventos = [(0, M("program_change", program=0)), (480, M("program_change", program=73))]
    pieza, d = importar(eventos + melodia([60, 62]))
    assert pieza.pistas[0].instrumento == "piano"
    assert "el canal 1 cambia de instrumento; se usa el primero (piano)" in de_tipo(d, INFO)


@prueba
def nombres_repetidos_e_invalidos():
    pistas = [[(0, Meta("track_name", name=n))] + melodia([60]) for n in ("Voz", "Voz", "la", "")]
    pieza, _ = importar([], *pistas)
    assert [p.nombre for p in pieza.pistas] == ["voz", "voz_2", "pista_la", "piano"]


@prueba
def nombres_validos():
    casos = {"Acompañamiento": "acompañamiento", "Mano Derecha": "mano_derecha",
             "la": "pista_la", "1st Violin": "pista_1st_violin", "Crème": "creme",
             "pista": "pista_pista", "  ": "piano", 'Señal: "A"/B': "señal_ab"}
    for texto, esperado in casos.items():
        assert nombre_valido(texto, "piano") == esperado, (texto, nombre_valido(texto, "piano"))
        assert es_nombre_valido(esperado)


# ───────────────────────── Configuración ─────────────────────────

@prueba
def sin_tempo_ni_compas_usa_los_de_midi():
    pieza, _ = importar(melodia([60, 64, 67]))
    assert (pieza.config.tempo, pieza.config.compas) == (120, (4, 4))


@prueba
def tempo_y_compas_del_archivo():
    director = [(0, Meta("set_tempo", tempo=mido.bpm2tempo(90))),
                (0, Meta("time_signature", numerator=6, denominator=8)),
                (0, Meta("key_signature", key="D"))]
    pieza, d = importar(director, melodia([62, 66, 69]))
    assert (pieza.config.tempo, pieza.config.compas, pieza.config.tonalidad) == \
           (90, (6, 8), ("re", "mayor"))
    assert pieza.pistas[0].duracion == 1440 and not d       # un compás de 6/8


@prueba
def cambios_de_tempo_y_compas_advierten():
    director = [(0, Meta("set_tempo", tempo=mido.bpm2tempo(100))),
                (1920, Meta("set_tempo", tempo=mido.bpm2tempo(80))),
                (3840, Meta("set_tempo", tempo=mido.bpm2tempo(80))),
                (0, Meta("time_signature", numerator=4, denominator=4)),
                (1920, Meta("time_signature", numerator=3, denominator=4))]
    pieza, d = importar(director, melodia([60] * 8))
    assert pieza.config.tempo == 100 and pieza.config.compas == (4, 4)
    assert de_tipo(d, ADVERTENCIA) == [
        "el tempo cambia 1 vez/veces en el archivo; Compás tiene un solo tempo y se usa el "
        "primero (100)",
        "el compás cambia 1 vez/veces en el archivo; se usa el primero (4/4)"]


@prueba
def titulo_y_autor():
    director = [(0, Meta("track_name", name='La "Pieza"')), (0, Meta("copyright", text="Ana P."))]
    pieza, _ = importar(director, melodia([60]))
    assert (pieza.config.titulo, pieza.config.autor) == ("La 'Pieza'", "Ana P.")


@prueba
def armaduras_del_archivo():
    casos = {"C": ("do", "mayor"), "Bb": ("sib", "mayor"), "F#m": ("fa#", "menor"),
             "Abm": ("lab", "menor"), "Cb": ("dob", "mayor"), "C#": ("do#", "mayor")}
    for clave, esperado in casos.items():
        assert tonalidad_de_armadura(clave) == esperado, clave


@prueba
def nombres_de_tonica():
    casos = {(0, "mayor"): "do", (1, "mayor"): "reb", (6, "mayor"): "fa#", (10, "mayor"): "sib",
             (5, "mayor"): "fa", (11, "mayor"): "si", (2, "menor"): "re", (8, "menor"): "sol#",
             (10, "menor"): "sib", (1, "menor"): "do#", (0, "menor"): "do"}
    for (clase, modo), esperado in casos.items():
        assert nombre_de_tonica(clase, modo) == esperado, (clase, modo)


def _alturas_a_notas(alturas, duraciones=None):
    duraciones = duraciones or [480] * len(alturas)
    notas, t = [], 0
    for a, d in zip(alturas, duraciones):
        notas.append(Nota(t, d, a))
        t += d
    return notas


@prueba
def tonalidad_estimada():
    do_mayor = _alturas_a_notas([60, 62, 64, 65, 67, 69, 71, 72, 67, 64, 60],
                                [480] * 10 + [1920])
    re_mayor = _alturas_a_notas([62, 64, 66, 67, 69, 71, 73, 74, 69, 66, 62],
                                [480] * 10 + [1920])
    la_menor = _alturas_a_notas([69, 71, 72, 74, 76, 77, 80, 81, 76, 72, 69],
                                [480] * 10 + [1920])
    assert estimar_tonalidad(do_mayor) == ("do", "mayor")
    assert estimar_tonalidad(re_mayor) == ("re", "mayor")
    assert estimar_tonalidad(la_menor) == ("la", "menor")


@prueba
def sin_armadura_se_deduce():
    pieza, d = importar(melodia([62, 64, 66, 67, 69, 71, 73, 74, 69, 66, 62]))
    assert pieza.config.tonalidad == ("re", "mayor")
    assert de_tipo(d, INFO) == ["el archivo no indica la tonalidad; por las notas parece re mayor"]


# ───────────────────────── Errores ─────────────────────────

@prueba
def archivo_invalido():
    pieza, d = desde_bytes(b"esto no es midi")
    assert pieza is None and [x.tipo for x in d] == [ERROR]
    assert d[0].mensaje.startswith("no es un archivo MIDI válido")


@prueba
def archivo_sin_notas():
    for pistas in ([[(0, Meta("track_name", name="vacía"))]], [nota(0, 480, 36, canal=9)]):
        pieza, d = desde_midi(archivo(*pistas))
        assert pieza is None and "el archivo no tiene notas que importar" in de_tipo(d, ERROR)


@prueba
def tipo_2_no_se_importa():
    pieza, d = desde_midi(archivo(melodia([60]), tipo=2))
    assert pieza is None and "tipo 2" in d[0].mensaje


# ───────────────────────── Línea de comandos ─────────────────────────

def _python():
    python = RAIZ / ".venv/bin/python"
    return str(python if python.exists() else sys.executable)


@prueba
def comando_importar_ir():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "escala.mid"
        a_midi(procesar((RAIZ / "pruebas/datos/escala.cps").read_text(encoding="utf-8"))[0])[0] \
            .save(ruta)
        r = subprocess.run([_python(), "-m", "compas", "importar", str(ruta), "--ir"],
                           cwd=RAIZ, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        datos = json.loads(r.stdout)
        esperado = json.loads((RAIZ / "pruebas/datos/escala.json").read_text(encoding="utf-8"))
        assert datos == esperado          # sin "origen", igual que el contrato


@prueba
def comando_importar_archivo_invalido():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "malo.mid"
        ruta.write_bytes(b"hola")
        r = subprocess.run([_python(), "-m", "compas", "importar", str(ruta), "--ir"],
                           cwd=RAIZ, capture_output=True, text=True)
        assert r.returncode == 1 and "no es un archivo MIDI válido" in r.stderr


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
