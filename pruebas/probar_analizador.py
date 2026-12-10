"""Pruebas del analizador semántico y del procesamiento completo (compas/procesar.py).

    python pruebas/probar_analizador.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from compas.diagnosticos import ADVERTENCIA, ERROR, INFO  # noqa: E402
from compas.ir import Pieza  # noqa: E402
from compas.procesar import procesar  # noqa: E402

PRUEBAS = []


def prueba(f):
    PRUEBAS.append(f)
    return f


def diagnosticos(codigo, tipo=None):
    _, lista = procesar(codigo)
    return [d for d in lista if tipo is None or d.tipo == tipo]


def un_solo(codigo, tipo, fragmento):
    """Exige exactamente un diagnóstico (de cualquier tipo) y que sea el esperado."""
    lista = diagnosticos(codigo)
    assert len(lista) == 1, f"se esperaba 1 diagnóstico; hay {[str(d) for d in lista]}"
    d = lista[0]
    assert d.tipo == tipo and fragmento in d.mensaje, f"se esperaba {tipo} con {fragmento!r}; hay {d}"
    return d


def ninguno(codigo):
    lista = diagnosticos(codigo)
    assert not lista, f"no se esperaban diagnósticos; hay {[str(d) for d in lista]}"


# ───────────────────────── Ejemplos ─────────────────────────

@prueba
def ejemplos_sin_diagnosticos():
    for ruta in sorted((RAIZ / "ejemplos").glob("*.cps")) + [RAIZ / "pruebas/datos/escala.cps"]:
        _, lista = procesar(ruta.read_text(encoding="utf-8"))
        assert not lista, f"{ruta.name}: {[str(d) for d in lista]}"


# ───────────────────────── Compases ─────────────────────────

@prueba
def compas_con_tiempos_de_mas():
    d = un_solo("pista a { do4 re4 mi4 fa4 sol4 | do4:redonda | }", ERROR,
                "el compás 1 de 'a' suma 5 tiempos; un compás de 4/4 tiene 4 tiempos")
    assert (d.linea, d.columna, d.compas) == (1, 32, 1)   # apunta a la barra


@prueba
def compas_ternario_y_tiempos_fraccionarios():
    un_solo("compás 3/4 pista a { do4 re4 mi4 | fa4:blanca | }", ERROR,
            "el compás 2 de 'a' suma 2 tiempos; un compás de 3/4 tiene 3 tiempos")
    un_solo("pista a { do4:corchea re4:negra | }", ERROR, "suma 1,5 tiempos")
    un_solo("compás 6/8 pista a { do4:negra. re4 | mi4:negra | }", ERROR,
            "suma 2 tiempos; un compás de 6/8 tiene 6 tiempos")


@prueba
def varios_compases_entre_barras_es_valido():
    ninguno("pista a { do4:redonda re4:redonda | mi4:redonda }")


@prueba
def ultimo_compas_incompleto():
    d = un_solo("pista a { do4:redonda | re4:negra }", ADVERTENCIA,
                "el último compás de 'a' está incompleto: suma 1 tiempo de 4 tiempos")
    assert d.compas == 2
    un_solo("pista a { do4 re4 mi4 }", ADVERTENCIA, "suma 3 tiempos de 4 tiempos")


@prueba
def barra_de_un_patron_se_reporta_una_vez():
    un_solo("patrón x { do4 re4 mi4 | } pista a { x x x }", ERROR, "(en el patrón 'x')")


@prueba
def barras_duplicadas_cuentan_como_una():
    ninguno("patrón x { do4:redonda | } pista a { x | x | }")


# ───────────────────────── Registro ─────────────────────────

@prueba
def notas_fuera_del_registro():
    lista = diagnosticos("pista a (flauta) { repetir 3 { do3 } la4 do8 }", ADVERTENCIA)
    mensajes = [d.mensaje for d in lista if "registro" in d.mensaje]
    assert mensajes == ["flauta: do3 está por debajo de su registro (do4 a do7)",
                        "flauta: do8 está por encima de su registro (do4 a do7)"], mensajes


@prueba
def registro_resume_despues_de_cinco():
    lista = diagnosticos("pista a (flauta) { do3 re3 mi3 fa3 sol3 la3 si3 do2 }", ADVERTENCIA)
    registro = [d.mensaje for d in lista if "registro" in d.mensaje]
    assert len(registro) == 6 and "3 nota(s) más" in registro[-1], registro


# ───────────────────────── Pistas ─────────────────────────

@prueba
def pistas_de_duracion_distinta():
    un_solo("pista a { do4:redonda | } pista b { do4:redonda | re4:redonda | }", ADVERTENCIA,
            "la pista 'a' dura 1 compás y 'b' dura 2 compases")


# ───────────────────────── Tonalidad ─────────────────────────

@prueba
def nota_fuera_de_la_tonalidad():
    un_solo("pista a { do4 re4 mi4 fa#4 | sol4 la4 si4 do5 | }", INFO, "fa#4 no pertenece a do mayor")
    un_solo("tonalidad fa mayor pista a { fa4 sol4 la4 sib4 | do5 re5 mi5 reb5 | }", INFO,
            "reb5 no pertenece a fa mayor")


@prueba
def muchas_notas_fuera_sugiere_declarar_la_tonalidad():
    un_solo("pista a { do#4 re#4 fa#4 sol#4 | }", INFO, "¿falta declarar la tonalidad?")


@prueba
def menor_acepta_la_sensible():
    ninguno("tonalidad la menor pista a { la4 si4 do5 re5 | mi5 fa5 sol#5 la5 | }")


@prueba
def notas_transpuestas_no_se_revisan_contra_la_tonalidad():
    codigo = "pista a { do4 re4 mi4 fa4 | transponer({ do4 re4 mi4 fa4 }, +1) | }"
    ninguno(codigo)
    pieza, _ = procesar(codigo)
    marcas = [n.origen.transformada for n in pieza.pistas[0].notas]
    assert marcas == [False] * 4 + [True] * 4
    assert Pieza.desde_json(pieza.a_json()).a_json() == pieza.a_json()


# ───────────────────────── Procesamiento completo ─────────────────────────

@prueba
def errores_del_constructor_detienen_el_analisis():
    lista = diagnosticos("pista a { fras do4 re4 }")
    assert [d.tipo for d in lista] == [ERROR] and "no está definido" in lista[0].mensaje


@prueba
def error_de_sintaxis_no_devuelve_pieza():
    pieza, lista = procesar("pista a { do4:negrita }")
    assert pieza is None and lista and lista[0].tipo == ERROR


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
