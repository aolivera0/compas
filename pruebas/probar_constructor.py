"""Pruebas del constructor de la IR y de las transformaciones (docs/semantica.md).

    python pruebas/probar_constructor.py
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from compas.constructor_ir import construir_desde_texto  # noqa: E402
from compas.diagnosticos import ERROR  # noqa: E402

COMPAS_4_4 = 1920
PRUEBAS = []


def prueba(f):
    PRUEBAS.append(f)
    return f


def construir(codigo):
    pieza, diagnosticos = construir_desde_texto(codigo)
    errores = [d for d in diagnosticos if d.tipo == ERROR]
    assert not errores, f"errores inesperados: {[str(e) for e in errores]}"
    return pieza


def notas(codigo, pista=0):
    """[(inicio, duracion, altura, velocidad)] de una pista."""
    p = construir(codigo).pistas[pista]
    return [(n.inicio, n.duracion, n.altura, n.velocidad) for n in p.notas]


def mensajes(codigo):
    _, diagnosticos = construir_desde_texto(codigo)
    return [(d.tipo, d.mensaje) for d in diagnosticos]


def tiene(codigo, tipo, fragmento):
    lista = mensajes(codigo)
    assert any(t == tipo and fragmento in m for t, m in lista), \
        f"se esperaba un {tipo} con {fragmento!r}; se obtuvo {lista}"


# ───────────────────────── Contrato y ejemplos ─────────────────────────

@prueba
def escala_igual_al_json():
    pieza = construir((RAIZ / "pruebas/datos/escala.cps").read_text(encoding="utf-8"))
    obtenido = pieza.a_json()
    for p in obtenido["pistas"]:
        for n in p["notas"]:
            n.pop("origen")
    esperado = json.loads((RAIZ / "pruebas/datos/escala.json").read_text(encoding="utf-8"))
    assert obtenido == esperado


@prueba
def ejemplos_sin_diagnosticos_y_con_compases_completos():
    for ruta in sorted((RAIZ / "ejemplos").glob("*.cps")):
        pieza, diagnosticos = construir_desde_texto(ruta.read_text(encoding="utf-8"))
        assert not diagnosticos, f"{ruta.name}: {[str(d) for d in diagnosticos]}"
        for pista in pieza.pistas:
            assert pista.duracion % COMPAS_4_4 == 0, f"{ruta.name}/{pista.nombre}"
            malas = [b.origen.linea for b in pista.barras if b.tiempo % COMPAS_4_4]
            assert not malas, f"{ruta.name}/{pista.nombre}: barras mal ubicadas en líneas {malas}"


@prueba
def origen_de_las_notas():
    pieza = construir("patrón x { re4 }\npista a {\n  do4 x\n}")
    do, re = pieza.pistas[0].notas
    assert (do.origen.linea, do.origen.columna, do.origen.longitud, do.origen.patron) == (3, 3, 3, None)
    assert (re.origen.linea, re.origen.columna, re.origen.patron) == (1, 12, "x")


@prueba
def usos_que_producen_cada_nota():
    # Línea 3: "  transponer(x, 2) x"; línea 4: "  repetir 2 { do4 }".
    pieza = construir("patrón x { re4 }\npista a {\n  transponer(x, 2) x\n  repetir 2 { do4 }\n}")
    mi, re, do1, do2 = pieza.pistas[0].notas
    transponer, x_dentro, x_fuera = (3, 3, 3, 19), (3, 14, 3, 15), (3, 20, 3, 21)
    assert mi.origen.usos == (transponer, x_dentro), mi.origen.usos
    assert re.origen.usos == (x_fuera,), re.origen.usos
    repetir = (4, 3, 4, 20)
    assert do1.origen.usos == do2.origen.usos == (repetir,), do1.origen.usos
    j = mi.origen.a_json()
    assert j["usos"] == [list(transponer), list(x_dentro)] and j["transformada"]
    assert "usos" not in construir("pista a { do4 }").pistas[0].notas[0].origen.a_json()


# ───────────────────────── Duraciones ─────────────────────────

@prueba
def duracion_heredada():
    assert [d for _, d, _, _ in notas("pista a { do4:corchea re4 mi4:blanca fa4 }")] == [240, 240, 960, 960]


@prueba
def patron_empieza_en_negra_y_no_cambia_la_figura_del_que_lo_usa():
    r = notas("patrón x { re4 } pista a { do4:corchea x mi4 }")
    assert [d for _, d, _, _ in r] == [240, 480, 240]


@prueba
def repetir_hereda_segun_el_texto():
    # En cada vuelta do4 hereda la blanca escrita antes del bloque, no la corchea de mi4.
    r = notas("pista a { re4:blanca repetir 2 { do4 mi4:corchea } sol4 }")
    assert [d for _, d, _, _ in r] == [960, 960, 240, 960, 240, 240]


@prueba
def puntillo_y_ligaduras():
    r = notas("pista a { do4:negra. re4:blanca~negra~corchea mi4 silencio:semicorchea. fa4 }")
    assert r[0][1] == 720 and r[1][1] == 960 + 480 + 240
    assert r[2][1] == 960                        # la ligadura no se hereda
    assert r[3][0] == 720 + 1680 + 960 + 180     # el silencio con puntillo avanza 180


@prueba
def acordes():
    r = notas("pista a { [do4 mi4@50 sol4]:blanca@70 [re4 fa4]> }")
    assert r[:3] == [(0, 960, 60, 70), (0, 960, 64, 50), (0, 960, 67, 70)]
    assert r[3:] == [(960, 960, 62, 100), (960, 960, 65, 100)]


# ───────────────────────── Intensidades ─────────────────────────

@prueba
def dinamica_acentos_y_velocidad_exacta():
    r = notas("pista a { do4 dinámica p re4 mi4> fa4^ sol4>@127 la4@100 dinámica fff si4^ }")
    assert [v for *_, v in r] == [80, 49, 69, 79, 127, 100, 127]


@prueba
def crescendo_y_diminuendo():
    r = notas("pista a { dinámica p crescendo f { do4 re4 mi4 fa4 } sol4 diminuendo pp { la4:blanca si4 } do5 }")
    assert [v for *_, v in r] == [49, 61, 73, 84, 96, 96, 65, 33]


@prueba
def patron_usa_la_dinamica_del_lugar_donde_se_usa():
    r = notas("patrón x { do4 } pista a { dinámica p x dinámica f x }")
    assert [v for *_, v in r] == [49, 96]


@prueba
def dinamica_dentro_de_un_patron_sigue_vigente():
    r = notas("patrón x { dinámica pp do4 } pista a { x re4 }")
    assert [v for *_, v in r] == [33, 33]


# ───────────────────────── Transformaciones ─────────────────────────

@prueba
def transponer():
    assert [a for _, _, a, _ in notas("pista a { transponer({ do4 mi4 }, -12) transponer({ do4 }, +2) }")] == [48, 52, 62]


@prueba
def retrogradar_respeta_silencios():
    r = notas("pista a { retrogradar({ do4:blanca re4:negra silencio }) }")
    assert [(i, a) for i, _, a, _ in r] == [(480, 62), (960, 60)]


@prueba
def invertir():
    assert [a for _, _, a, _ in notas("pista a { invertir({ do4 mi4 sol4 }) }")] == [60, 56, 53]


@prueba
def aumentar_y_disminuir():
    # mi4 y fa4 heredan la corchea escrita antes, dentro del bloque de aumentar.
    r = notas("pista a { aumentar({ do4:corchea re4 }) disminuir({ mi4 }) fa4 }")
    assert [(i, d) for i, d, _, _ in r] == [(0, 480), (480, 480), (960, 120), (1080, 240)]


@prueba
def transformaciones_anidadas_y_sobre_patrones():
    r = notas("patrón m { do4 re4 } pista a { retrogradar(transponer(m, +2)) }")
    assert [(i, a) for i, _, a, _ in r] == [(0, 64), (480, 62)]


@prueba
def transformar_conserva_las_velocidades():
    r = notas("pista a { retrogradar({ dinámica p do4 dinámica f re4 }) }")
    assert [(a, v) for _, _, a, v in r] == [(62, 96), (60, 49)]


@prueba
def barras_dentro_de_patrones_y_transformaciones():
    pieza = construir("patrón m { do4:blanca re4 | } pista a { m retrogradar(m) aumentar(m) }")
    assert [b.tiempo for b in pieza.pistas[0].barras] == [1920, 1920, 3840 + 3840]


# ───────────────────────── Diagnósticos ─────────────────────────

@prueba
def patron_no_definido_sugiere_el_parecido():
    tiene("patrón frase { do4 } pista a { fras }", ERROR, "¿quisiste decir 'frase'?")


@prueba
def recursion_entre_patrones():
    tiene("patrón a1 { do4 b1 } patrón b1 { a1 } pista p1 { a1 }", ERROR, "a1 → b1 → a1")


@prueba
def intensidades_fuera_de_rango():
    tiene("pista a { do4@0 }", ERROR, "@0 equivale a soltar la nota")
    tiene("pista a { [do4 mi4]@200 }", ERROR, "@200 está fuera del rango")


@prueba
def errores_de_estructura():
    tiene("pista a { repetir 0 { do4 } }", ERROR, "al menos 1 repetición")
    tiene("pista a { transponer({ sol9 }, +1) }", ERROR, "fuera del rango MIDI")
    tiene("pista a { la9 }", ERROR, "más aguda que sol9")
    tiene("pista a { do4 } pista a { re4 }", ERROR, "ya existe una pista llamada 'a'")
    tiene("patrón x { do4 } patrón x { re4 } pista a { x }", ERROR, "ya se definió")
    tiene("tempo 100", ERROR, "no tiene ninguna pista")
    tiene("tempo 0 pista a { do4 }", ERROR, "tempo debe ser mayor que 0")


@prueba
def advertencias_e_informacion():
    tiene("tempo 90 tempo 100 pista a { do4 }", "advertencia", "vale la última")
    tiene("compás 4/3 pista a { do4 }", "advertencia", "denominador")
    tiene("pista a { dinámica f crescendo p { do4 } }", "advertencia", "¿quisiste diminuendo?")
    tiene("pista a { diminuendo ff { do4 } }", "advertencia", "¿quisiste crescendo?")
    tiene("pista a { [do4 do4] }", "advertencia", "repetida en el acorde")
    tiene("pista a (kazoo) { do4 }", "info", "instrumento desconocido")
    tiene("patrón x { do4 } pista a { re4 }", "info", "se define pero no se usa")


@prueba
def instrumento_sin_tildes_ni_mayusculas():
    assert construir("pista a (Violín) { la4 }").pistas[0].instrumento == "violin"


@prueba
def configuracion_global_aunque_vaya_al_final():
    pieza = construir("pista a { do4 } tempo 90 compás 3/4 tonalidad sib menor")
    assert (pieza.config.tempo, pieza.config.compas, pieza.config.tonalidad) == (90, (3, 4), ("sib", "menor"))
    assert pieza.config.ticks_por_compas == 1440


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
