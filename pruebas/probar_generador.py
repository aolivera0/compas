"""Pruebas del generador de código (compas/generador.py) y de la ida y vuelta completa.

    python pruebas/probar_generador.py

La propiedad central: compilar el código generado da las mismas notas que la IR de
la que salió (en modo exacto, también las mismas velocidades).
"""
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from compas.diagnosticos import ERROR, INFO  # noqa: E402
from compas.generador import (descomponer, elegir_dinamica, generar, marca,  # noqa: E402
                              nombrador, separar_voces, texto_duracion)
from compas.ir import Configuracion, Nota, Pieza, Pista  # noqa: E402
from compas.midi_entrada import desde_bytes  # noqa: E402
from compas.midi_salida import a_bytes  # noqa: E402
from compas.procesar import procesar  # noqa: E402

PRUEBAS = []


def prueba(f):
    PRUEBAS.append(f)
    return f


EJEMPLOS = sorted((RAIZ / "ejemplos").glob("*.cps")) + [RAIZ / "pruebas/datos/escala.cps"]
MODOS = [(p, i) for p in (False, True) for i in ("legible", "exacta")]


def pieza_de(codigo):
    pieza, diagnosticos = procesar(codigo)
    assert pieza is not None, [str(d) for d in diagnosticos]
    return pieza


def notas(pieza, velocidad=True):
    return Counter((n.inicio, n.duracion, n.altura) + ((n.velocidad,) if velocidad else ())
                   for p in pieza.pistas for n in p.notas)


def ida_y_vuelta(pieza, **opciones):
    """Genera el código, lo compila y exige que no tenga errores."""
    codigo = generar(pieza, **opciones)
    nueva, diagnosticos = procesar(codigo)
    assert nueva is not None and not [d for d in diagnosticos if d.tipo == ERROR], \
        f"el código generado tiene errores: {[str(d) for d in diagnosticos]}\n{codigo}"
    return codigo, nueva, diagnosticos


def cuerpo(codigo, pista):
    """Líneas del cuerpo de una pista del código generado, sin sangría."""
    lineas = codigo.splitlines()
    inicio = next(i for i, l in enumerate(lineas) if l.startswith(f"pista {pista} "))
    fin = lineas.index("}", inicio)
    return [l.strip() for l in lineas[inicio + 1:fin]]


def una_pista(notas_, duracion=None, nombre="a", instrumento="piano", **config):
    duracion = duracion if duracion is not None else max(n.fin for n in notas_)
    return Pieza(Configuracion(**config), [Pista(nombre, instrumento, notas_, duracion=duracion)])


# ───────────────────────── Piezas sueltas ─────────────────────────

@prueba
def duraciones():
    casos = {480: (480,), 1440: (1440,), 2880: (2880,), 180: (180,), 1680: (1440, 240),
             420: (240, 180), 3840: (1920, 1920), 4800: (1920, 1920, 960),
             2100: (1920, 180), 600: (480, 120), 60: None, 100: None, 0: None}
    for ticks, esperado in casos.items():
        assert descomponer(ticks) == esperado, (ticks, descomponer(ticks))
    for ticks in range(120, 8000, 60):
        assert sum(descomponer(ticks)) == ticks, ticks
    assert texto_duracion((960, 480)) == ":blanca~negra"
    assert texto_duracion((720,)) == ":negra."


@prueba
def nombres_de_nota_segun_la_tonalidad():
    casos = [(("do", "mayor"), 61, "do#4"), (("fa", "mayor"), 70, "sib4"),
             (("re", "menor"), 61, "do#4"), (("re", "menor"), 70, "sib4"),
             (("la", "menor"), 68, "sol#4"), (("do", "menor"), 63, "mib4"),
             (("do", "menor"), 71, "si4"), (("mib", "mayor"), 68, "lab4"),
             (("mi", "mayor"), 68, "sol#4"), (("do", "mayor"), 12, "do0"),
             (("do", "mayor"), 127, "sol9")]
    for tonalidad, altura, esperado in casos:
        assert nombrador(*tonalidad)(altura) == esperado, (tonalidad, altura)


@prueba
def marcas_de_intensidad():
    assert [marca(v, 80, "exacta") for v in (80, 100, 110, 90, 127)] == \
           ["", ">", "^", "@90", "@127"]
    assert marca(127, 112, "exacta") == ">"             # 112 + 20 se limita a 127
    assert [marca(v, 80, "legible") for v in (80, 90, 91, 100, 106, 115, 30)] == \
           ["", "", ">", ">", "^", "^", ""]


@prueba
def eleccion_de_dinamica():
    assert elegir_dinamica([], "p", "legible") == "p"
    assert elegir_dinamica([84, 86], "mf", "legible") == "mf"          # cerca: se mantiene
    assert elegir_dinamica([110, 112, 115], "mf", "legible") == "ff"
    assert elegir_dinamica([96, 96, 116], "mf", "exacta") == "f"       # 116 = f + acento
    assert elegir_dinamica([90, 91], "mf", "exacta") == "mf"           # ninguna sirve: la actual


@prueba
def voces_y_acordes():
    voces = separar_voces([Nota(0, 960, 60), Nota(0, 960, 64), Nota(0, 960, 64, 90),
                           Nota(0, 480, 72), Nota(480, 480, 74)])
    assert [[(e.inicio, e.duracion, [n.altura for n in e.notas]) for e in v] for v in voces] == \
           [[(0, 480, [72]), (480, 480, [74])], [(0, 960, [60, 64])]]
    assert voces[1][0].notas[1].velocidad == 90           # nota repetida: queda una


# ───────────────────────── Código generado ─────────────────────────

@prueba
def omite_las_duraciones_heredadas():
    codigo = generar(pieza_de("pista a { do4 re4 mi4:corchea fa4 sol4:negra }"))
    assert cuerpo(codigo, "a") == ["do4 re4 mi4:corchea fa4 sol4:negra |"]


@prueba
def configuracion_y_encabezado():
    codigo = generar(pieza_de('título "Vals" autor "Ana" tempo 90 compás 3/4 '
                              "tonalidad sib mayor pista voz (violín) { sib4:blanca. | }"))
    assert codigo.startswith('título "Vals"\nautor "Ana"\ntempo 90\ncompás 3/4\n'
                             "tonalidad sib mayor\n\npista voz (violin) {\n")


@prueba
def nota_que_cruza_la_barra_no_lleva_barra():
    codigo, nueva, d = ida_y_vuelta(pieza_de("pista a { do4:blanca. re4 silencio:blanca | }"))
    assert cuerpo(codigo, "a") == ["do4:blanca. re4 silencio:blanca |"]
    assert not d


@prueba
def silencios_largos_se_parten_en_las_barras():
    pieza = una_pista([Nota(0, 1920, 60), Nota(3 * 1920, 1920, 62)])
    codigo, nueva, _ = ida_y_vuelta(pieza)
    assert cuerpo(codigo, "a") == ["do4:redonda |", "silencio |", "silencio |", "re4 |"]


@prueba
def silencio_final_se_conserva():
    pieza = una_pista([Nota(0, 480, 60)], duracion=3840)
    codigo, nueva, _ = ida_y_vuelta(pieza)
    assert nueva.pistas[0].duracion == 3840
    assert cuerpo(codigo, "a") == ["do4 silencio:blanca. |", "silencio:redonda |"]


@prueba
def notas_superpuestas_van_a_otra_voz():
    pieza = una_pista([Nota(0, 1920, 48), Nota(0, 480, 60), Nota(480, 480, 62),
                       Nota(960, 960, 64)], nombre="piano")
    codigo, nueva, _ = ida_y_vuelta(pieza, intensidad="exacta")
    assert [p.nombre for p in nueva.pistas] == ["piano", "piano_voz2"]
    assert notas(nueva) == notas(pieza)
    assert "// la pista 'piano' tiene notas que se superponen y se escribe como 2 pistas" in codigo


@prueba
def acorde_con_velocidades_distintas():
    pieza = una_pista([Nota(0, 960, 60, 70), Nota(0, 960, 64, 80), Nota(0, 960, 67, 100)])
    codigo, nueva, _ = ida_y_vuelta(pieza, intensidad="exacta")
    assert cuerpo(codigo, "a")[0] == "[do4@70 mi4 sol4@100]:blanca"
    assert notas(nueva) == notas(pieza)


@prueba
def notas_demasiado_graves_se_omiten():
    pieza = una_pista([Nota(0, 480, 5), Nota(480, 480, 60)], duracion=1920)
    codigo, nueva, _ = ida_y_vuelta(pieza)
    assert codigo.startswith("// se omitieron 1 nota(s) por debajo de do0\n")
    assert [n.altura for n in nueva.pistas[0].notas] == [60]


@prueba
def tiempos_fuera_de_la_rejilla_se_ajustan():
    pieza = una_pista([Nota(0, 470, 60), Nota(470, 60, 62), Nota(530, 1390, 64)], duracion=1920)
    codigo, nueva, _ = ida_y_vuelta(pieza)
    assert "// se ajustaron 3 nota(s) a la rejilla de semicorchea" in codigo
    # 530 cae en 480: mi4 empieza con re4 y, como duran distinto, va en otra voz.
    assert sorted(notas(nueva, False)) == [(0, 480, 60), (480, 120, 62), (480, 1440, 64)]


@prueba
def otra_resolucion_se_escala():
    pieza = una_pista([Nota(0, 240, 60), Nota(240, 120, 62)], duracion=960, ppq=240)
    _, nueva, _ = ida_y_vuelta(pieza)
    assert [(n.inicio, n.duracion) for n in nueva.pistas[0].notas] == [(0, 480), (480, 240)]


@prueba
def nombres_y_textos_invalidos():
    pieza = una_pista([Nota(0, 1920, 69)], nombre="la", instrumento="theremin",
                      titulo='Mi "obra"\nfinal')
    codigo, nueva, _ = ida_y_vuelta(pieza)
    assert 'título "Mi \'obra\' final"' in codigo
    assert (nueva.pistas[0].nombre, nueva.pistas[0].instrumento) == ("pista_la", "piano")


@prueba
def pieza_sin_notas():
    pieza = Pieza(Configuracion(), [Pista("vacia", "piano", [], duracion=1920)])
    codigo, nueva, _ = ida_y_vuelta(pieza)
    assert cuerpo(codigo, "vacia") == ["silencio:redonda |"]


@prueba
def intensidad_desconocida():
    try:
        generar(Pieza(), intensidad="fuerte")
    except ValueError:
        return
    raise AssertionError("se esperaba ValueError")


# ───────────────────────── Patrones ─────────────────────────

@prueba
def compases_seguidos_iguales_se_repiten():
    codigo = generar(pieza_de("pista a { repetir 4 { do4 mi4 sol4 do5 | } re4:redonda | }"),
                     detectar_patrones=True)
    assert cuerpo(codigo, "a") == ["repetir 4 { do4 mi4 sol4 do5 | }", "re4:redonda |"]
    assert "patrón" not in codigo


@prueba
def compases_de_silencio_seguidos_van_en_un_repetir():
    # 4/4: cinco compases enteros de silencio entre dos notas.
    pieza = una_pista([Nota(0, 1920, 60), Nota(6 * 1920, 1920, 62)])
    codigo, nueva, _ = ida_y_vuelta(pieza, detectar_patrones=True)
    assert notas(nueva) == notas(pieza), codigo
    assert cuerpo(codigo, "a") == ["do4:redonda |", "repetir 5 { silencio:redonda | }",
                                   "re4 |"], codigo
    # 3/4: el compás entero es una blanca con puntillo; un solo compás no se agrupa.
    pieza = una_pista([Nota(0, 1440, 60), Nota(1440 * 4, 480, 62),
                       Nota(1440 * 6, 1440, 64)], compas=(3, 4))
    codigo, nueva, _ = ida_y_vuelta(pieza, detectar_patrones=True)
    assert notas(nueva) == notas(pieza), codigo
    assert cuerpo(codigo, "a")[1:4] == ["repetir 3 { silencio:blanca. | }",
                                        "re4:negra silencio:blanca |", "silencio:blanca. |"], codigo
    # Sin patrones, cada compás sigue en su línea.
    codigo = generar(una_pista([Nota(0, 1920, 60), Nota(6 * 1920, 1920, 62)]))
    assert cuerpo(codigo, "a").count("silencio |") == 5, codigo


@prueba
def frases_repetidas_se_vuelven_patrones():
    codigo, nueva, _ = ida_y_vuelta(pieza_de(
        "patrón frase { do4 re4 mi4 fa4 | sol4:blanca sol4 | }\n"
        "pista a { frase do5:redonda | frase }\npista b { frase }"), detectar_patrones=True)
    assert "patrón motivo_1 {\n  do4 re4 mi4 fa4 |\n  sol4:blanca sol4 |\n}" in codigo
    assert cuerpo(codigo, "a") == ["motivo_1", "do5:redonda |", "motivo_1"]
    assert cuerpo(codigo, "b") == ["motivo_1"]


@prueba
def repetir_no_mezcla_dinamicas():
    notas_ = [Nota(c * 1920 + j * 480, 480, a, v)
              for c, v in enumerate([80, 80, 112, 112]) for j, a in enumerate([60, 64, 67, 72])]
    pieza = una_pista(notas_)
    for intensidad in ("legible", "exacta"):
        codigo, nueva, _ = ida_y_vuelta(pieza, detectar_patrones=True, intensidad=intensidad)
        assert notas(nueva) == notas(pieza), codigo
        assert cuerpo(codigo, "a") == ["repetir 2 { motivo_1 }", "dinámica ff",
                                       "repetir 2 { motivo_1 }"] or \
               cuerpo(codigo, "a") == ["repetir 2 { do4 mi4 sol4 do5 | }", "dinámica ff",
                                       "repetir 2 { do4 mi4 sol4 do5 | }"], codigo


@prueba
def patron_no_cruza_un_cambio_de_dinamica():
    codigo, nueva, _ = ida_y_vuelta(pieza_de(
        "patrón frase { do4 re4 mi4 fa4 | sol4 la4 si4 do5 | }\n"
        "pista a { frase dinámica ff frase }"), detectar_patrones=True, intensidad="exacta")
    assert notas(nueva) == notas(pieza_de("patrón frase { do4 re4 mi4 fa4 | sol4 la4 si4 do5 | }\n"
                                          "pista a { frase dinámica ff frase }"))


# ───────────────────────── Crescendo y diminuendo ─────────────────────────

ESCALA = "do4 re4 mi4 fa4 | sol4 la4 si4 do5 |"


@prueba
def crescendo_y_diminuendo_se_recuperan():
    """En modo exacto, el crescendo del código vuelve sin un solo '@'."""
    for codigo in (f"pista a {{ dinámica p crescendo f {{ {ESCALA} }} {ESCALA} }}",
                   f"pista a {{ dinámica ff diminuendo pp {{ {ESCALA} }} }}",
                   f"pista a {{ {ESCALA} crescendo ff {{ {ESCALA} }} }}"):
        original = pieza_de(codigo)
        generado, nueva, _ = ida_y_vuelta(original, intensidad="exacta")
        assert notas(nueva) == notas(original), generado
        assert "@" not in generado, generado
    generado = generar(pieza_de(f"pista a {{ dinámica p crescendo f {{ {ESCALA} }} {ESCALA} }}"),
                       intensidad="exacta")
    assert cuerpo(generado, "a") == ["dinámica p", "crescendo f {", "do4 re4 mi4 fa4 |",
                                     "sol4 la4 si4 do5 |", "}", "do4 re4 mi4 fa4 |",
                                     "sol4 la4 si4 do5 |"], generado
    generado = generar(pieza_de(f"pista a {{ dinámica ff diminuendo pp {{ {ESCALA} }} }}"),
                       intensidad="exacta")
    assert cuerpo(generado, "a")[:2] == ["dinámica ff", "diminuendo pp {"], generado


@prueba
def crescendo_tocado_a_mano_en_modo_legible():
    """Velocidades que suben poco a poco, con algo de ruido: un crescendo, no una
    dinámica por compás."""
    ruido = [3, -2, 0, 4, -3, 1, -1, 2, 0, -4, 3, -2, 1, 0, -3, 2]
    notas_ = [Nota(i * 480, 480, 60 + i % 8, 49 + round(47 * i / 16) + ruido[i]) for i in range(16)]
    codigo, nueva, _ = ida_y_vuelta(una_pista(notas_), intensidad="legible")
    lineas = cuerpo(codigo, "a")
    assert lineas[0] in ("crescendo f {", "dinámica p") and \
           any(l.startswith("crescendo") for l in lineas), codigo
    for antes, despues in zip(notas_, nueva.pistas[0].notas):
        assert abs(antes.velocidad - despues.velocidad) <= 6 + 4, (antes, despues)


@prueba
def sin_crescendo_donde_no_hay():
    """Ni en velocidades que alternan (bajo de la estrellita), ni en un cambio brusco,
    ni en velocidades planas."""
    alterna = [Nota(i * 960, 960, 48, (80, 60)[i % 2]) for i in range(8)]
    brusco = [Nota(i * 480, 480, 60, 80 if i < 8 else 112) for i in range(16)]
    plano = [Nota(i * 480, 480, 60, 80) for i in range(16)]
    for notas_ in (alterna, brusco, plano):
        for intensidad in ("legible", "exacta"):
            codigo, nueva, _ = ida_y_vuelta(una_pista(notas_), intensidad=intensidad)
            assert "crescendo" not in codigo and "diminuendo" not in codigo, codigo
            if intensidad == "exacta":
                assert notas(nueva) == notas(una_pista(notas_)), codigo


@prueba
def patron_no_entra_en_un_crescendo():
    codigo = (f"patrón frase {{ {ESCALA} }}\n"
              "pista a { dinámica p frase crescendo f { frase } frase frase }")
    original = pieza_de(codigo)
    generado, nueva, _ = ida_y_vuelta(original, detectar_patrones=True, intensidad="exacta")
    assert notas(nueva) == notas(original), generado
    assert "crescendo f {" in generado, generado


# ───────────────────────── Ida y vuelta ─────────────────────────

@prueba
def ejemplos_vuelven_con_las_mismas_notas():
    for ruta in EJEMPLOS:
        original = pieza_de(ruta.read_text(encoding="utf-8"))
        for patrones, intensidad in MODOS:
            codigo, nueva, d = ida_y_vuelta(original, detectar_patrones=patrones,
                                            intensidad=intensidad)
            assert notas(nueva, intensidad == "exacta") == notas(original, intensidad == "exacta"), \
                f"{ruta.name} ({patrones}, {intensidad})"
            assert [p.nombre for p in nueva.pistas] == [p.nombre for p in original.pistas]
            # Solo información (notas transpuestas fuera de la tonalidad), nada más.
            assert all(x.tipo == INFO for x in d), f"{ruta.name}: {[str(x) for x in d]}"


@prueba
def cps_midi_cps_midi():
    """La prueba de ida y vuelta del plan: .cps -> .mid -> .cps -> .mid, mismas notas."""
    for ruta in EJEMPLOS:
        original = pieza_de(ruta.read_text(encoding="utf-8"))
        primero, _ = desde_bytes(a_bytes(original)[0])
        codigo = generar(primero, detectar_patrones=True, intensidad="exacta")
        segundo, _ = desde_bytes(a_bytes(pieza_de(codigo))[0])
        assert notas(segundo) == notas(original), ruta.name
        assert segundo.config == primero.config, ruta.name


@prueba
def midi_desordenado_genera_codigo_valido():
    """Notas fuera de rejilla, superpuestas y de duraciones raras: el código compila."""
    import mido
    midi = mido.MidiFile(ticks_per_beat=96)
    pista = mido.MidiTrack()
    eventos = []
    for k in range(40):
        inicio = k * 37
        eventos += [(inicio, "note_on", 48 + k % 25, 30 + 2 * k), (inicio + 53 + k % 7 * 11,
                                                                   "note_off", 48 + k % 25, 0)]
    ahora = 0
    for t, tipo, nota, v in sorted(eventos):
        pista.append(mido.Message(tipo, note=nota, velocity=v, time=t - ahora))
        ahora = t
    midi.tracks.append(pista)
    import io
    datos = io.BytesIO()
    midi.save(file=datos)
    pieza, _ = desde_bytes(datos.getvalue())
    for patrones, intensidad in MODOS:
        _, nueva, _ = ida_y_vuelta(pieza, detectar_patrones=patrones, intensidad=intensidad)
        assert notas(nueva, intensidad == "exacta") == notas(pieza, intensidad == "exacta")


# ───────────────────────── Línea de comandos ─────────────────────────

@prueba
def comando_importar():
    python = RAIZ / ".venv/bin/python"
    python = str(python if python.exists() else sys.executable)
    with tempfile.TemporaryDirectory() as carpeta:
        midi = Path(carpeta) / "himno.mid"
        cps = Path(carpeta) / "himno.cps"
        original = pieza_de((RAIZ / "ejemplos/himno_alegria.cps").read_text(encoding="utf-8"))
        midi.write_bytes(a_bytes(original)[0])
        r = subprocess.run([python, "-m", "compas", "importar", str(midi), "--intensidad", "exacta"],
                           cwd=RAIZ, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        assert "himno.cps" in r.stdout
        nueva = pieza_de(cps.read_text(encoding="utf-8"))
        assert notas(nueva) == notas(original)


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
