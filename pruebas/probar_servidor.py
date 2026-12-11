"""Pruebas del servidor del editor (compas/servidor.py), con el cliente de prueba de Flask.

    python pruebas/probar_servidor.py
"""
import io
import json
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import mido  # noqa: E402

from compas import servidor  # noqa: E402
from compas.midi_salida import a_bytes  # noqa: E402
from compas.procesar import procesar  # noqa: E402

PRUEBAS = []
cliente = servidor.app.test_client()

ESCALA = (RAIZ / "pruebas/datos/escala.cps").read_text(encoding="utf-8")
ESCALA_JSON = json.loads((RAIZ / "pruebas/datos/escala.json").read_text(encoding="utf-8"))
HIMNO = (RAIZ / "ejemplos/himno_alegria.cps").read_text(encoding="utf-8")


def prueba(f):
    PRUEBAS.append(f)
    return f


def notas(pieza_json, velocidad=True):
    return Counter((n["inicio"], n["duracion"], n["altura"]) + ((n["velocidad"],) if velocidad else ())
                   for p in pieza_json["pistas"] for n in p["notas"])


def sin_origen(pieza_json):
    for p in pieza_json["pistas"]:
        for n in p["notas"]:
            n.pop("origen", None)
    return pieza_json


def mensaje(r):
    return r.get_json()["diagnosticos"][0]["mensaje"]


def midi_de(codigo):
    pieza, _ = procesar(codigo)
    return a_bytes(pieza)[0]


def subir(datos, nombre="cancion.mid", **formulario):
    return cliente.post("/importar", content_type="multipart/form-data",
                        data={"archivo": (io.BytesIO(datos), nombre), **formulario})


# ───────────────────────── /compilar ─────────────────────────

@prueba
def compilar_devuelve_la_pieza_del_contrato():
    r = cliente.post("/compilar", json={"codigo": ESCALA})
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["diagnosticos"] == []
    assert list(datos) == ["config", "pistas", "diagnosticos"]
    assert sin_origen({k: datos[k] for k in ("config", "pistas")}) == ESCALA_JSON


@prueba
def compilar_trae_el_origen_de_cada_nota():
    datos = cliente.post("/compilar", json={"codigo": "pista a {\n  do4 re4\n}"}).get_json()
    assert [n["origen"] for n in datos["pistas"][0]["notas"]] == [
        {"linea": 2, "columna": 3, "longitud": 3}, {"linea": 2, "columna": 7, "longitud": 3}]


@prueba
def compilar_con_error_de_sintaxis_solo_diagnosticos():
    r = cliente.post("/compilar", json={"codigo": "pista a { do4:negrita }"})
    datos = r.get_json()
    assert r.status_code == 200 and list(datos) == ["diagnosticos"]
    d = datos["diagnosticos"][0]
    assert d["tipo"] == "error" and d["linea"] == 1 and d["columna"] == 15


@prueba
def compilar_con_error_semantico_trae_la_pieza():
    datos = cliente.post("/compilar", json={"codigo": "pista a { do4 re4 | }"}).get_json()
    assert datos["pistas"] and datos["diagnosticos"][0]["tipo"] == "error"
    assert datos["diagnosticos"][0]["compas"] == 1


@prueba
def compilar_conserva_tildes():
    r = cliente.post("/compilar", json={"codigo": HIMNO})
    assert "Alegría" in r.get_data(as_text=True)          # sin \\u00ed


@prueba
def compilar_peticion_mal_formada():
    for cuerpo in ({}, {"codigo": 5}, None):
        r = cliente.post("/compilar", json=cuerpo) if cuerpo is not None else \
            cliente.post("/compilar", data="no es json")
        assert r.status_code == 400, cuerpo
        assert mensaje(r) == "se esperaba un JSON con el campo 'codigo'"


# ───────────────────────── /generar ─────────────────────────

@prueba
def generar_desde_la_pieza():
    r = cliente.post("/generar", json=ESCALA_JSON)
    assert r.status_code == 200
    codigo = r.get_json()["codigo"]
    assert "pista melodia (piano) {" in codigo and "patrón" not in codigo
    pieza, _ = procesar(codigo)
    assert notas(sin_origen(pieza.a_json()), False) == notas(ESCALA_JSON, False)


@prueba
def generar_acepta_las_notas_con_origen():
    compilada = cliente.post("/compilar", json={"codigo": HIMNO}).get_json()
    del compilada["diagnosticos"]
    compilada["pistas"][0]["notas"][0]["origen"]["otro_campo"] = 1   # no debe romper nada
    r = cliente.post("/generar", json=compilada)
    assert r.status_code == 200, r.get_json()


@prueba
def generar_exacto_con_patrones():
    pieza = cliente.post("/compilar", json={"codigo": HIMNO}).get_json()
    pieza["opciones"] = {"patrones": True, "intensidad": "exacta"}
    codigo = cliente.post("/generar", json=pieza).get_json()["codigo"]
    assert "patrón motivo_1" in codigo
    vuelta = cliente.post("/compilar", json={"codigo": codigo}).get_json()
    assert notas(vuelta) == notas(pieza)


@prueba
def generar_nota_dibujada_en_el_piano_roll():
    pieza = {"config": {"tempo": 90, "compas": [3, 4], "tonalidad": "re mayor"},
             "pistas": [{"nombre": "nueva", "instrumento": "flauta",
                         "notas": [{"inicio": 0, "duracion": 720, "altura": 66},
                                   {"inicio": 720, "duracion": 720, "altura": 73,
                                    "velocidad": 100}]}]}
    codigo = cliente.post("/generar", json=pieza).get_json()["codigo"]
    assert "pista nueva (flauta) {" in codigo and "fa#4:negra. do#5 |" in codigo


@prueba
def generar_rechaza_valores_imposibles():
    casos = [
        ({"pistas": "no"}, "se esperaba un JSON con el campo 'pistas'"),
        ({"pistas": [{"notas": []}]}, "la pista 1 no tiene 'nombre'"),
        ({"pistas": [{"nombre": "a", "notas": [{"inicio": 0, "duracion": 480, "altura": 200}]}]},
         "pista 'a', nota 1: 'altura' debe ser un entero de 0 a 127"),
        ({"pistas": [{"nombre": "a", "notas": [{"inicio": -1, "duracion": 480, "altura": 60}]}]},
         "pista 'a', nota 1: 'inicio' debe ser un entero desde 0"),
        ({"pistas": [{"nombre": "a", "notas": [{"inicio": 0, "duracion": 0, "altura": 60}]}]},
         "pista 'a', nota 1: 'duracion' debe ser un entero desde 1"),
        ({"pistas": [{"nombre": "a", "notas": [{"inicio": 0, "duracion": 480, "altura": 60,
                                                "velocidad": 0}]}]},
         "pista 'a', nota 1: 'velocidad' debe ser un entero de 1 a 127"),
        ({"config": {"tempo": 0}, "pistas": []}, "'tempo' debe ser un entero positivo"),
        ({"config": {"compas": [4]}, "pistas": []}, "'compas' debe ser [numerador, denominador]"),
        ({"config": {"tonalidad": "H dur"}, "pistas": []},
         "'tonalidad' debe ser como \"sol mayor\" o \"fa# menor\""),
        ({"pistas": [], "opciones": {"intensidad": "fuerte"}},
         "'intensidad' debe ser 'legible' o 'exacta'"),
    ]
    for cuerpo, esperado in casos:
        r = cliente.post("/generar", json=cuerpo)
        assert r.status_code == 400 and mensaje(r) == esperado, (cuerpo, r.get_json())


# ───────────────────────── /importar ─────────────────────────

@prueba
def importar_un_midi():
    r = subir(midi_de(HIMNO))
    assert r.status_code == 200
    datos = r.get_json()
    assert list(datos) == ["codigo", "config", "pistas", "diagnosticos"]
    assert "patrón motivo_1" in datos["codigo"]           # por defecto, con patrones
    assert datos["config"]["titulo"] == "Himno de la Alegría"
    assert notas(datos, False) == notas(cliente.post("/compilar", json={"codigo": HIMNO})
                                        .get_json(), False)
    # La pieza es la del código generado: cada nota apunta a su lugar en ese código.
    lineas = datos["codigo"].splitlines()
    for p in datos["pistas"]:
        for n in p["notas"]:
            o = n["origen"]
            assert lineas[o["linea"] - 1][o["columna"] - 1:].startswith(("do", "re", "mi", "fa",
                                                                          "sol", "la", "si"))


@prueba
def importar_sin_patrones_y_exacto():
    datos = subir(midi_de(HIMNO), patrones="false", intensidad="exacta").get_json()
    assert "patrón" not in datos["codigo"]
    assert notas(datos) == notas(cliente.post("/compilar", json={"codigo": HIMNO}).get_json())


@prueba
def importar_trae_los_avisos_del_midi():
    midi = mido.MidiFile()
    pista = mido.MidiTrack([mido.Message("note_on", note=60, velocity=80),
                            mido.Message("note_off", note=60, time=480),
                            mido.Message("note_on", note=36, velocity=80, channel=9),
                            mido.Message("note_off", note=36, channel=9, time=120)])
    midi.tracks.append(pista)
    salida = io.BytesIO()
    midi.save(file=salida)
    datos = subir(salida.getvalue()).get_json()
    mensajes = [d["mensaje"] for d in datos["diagnosticos"]]
    assert any("percusión" in m for m in mensajes) and datos["pistas"]


@prueba
def importar_archivo_danado():
    r = subir(b"esto no es un midi")
    assert r.status_code == 200 and list(r.get_json()) == ["diagnosticos"]
    assert mensaje(r).startswith("no es un archivo MIDI válido")


@prueba
def importar_sin_archivo():
    r = cliente.post("/importar", data={})
    assert r.status_code == 400 and mensaje(r) == "se esperaba un archivo .mid en el campo 'archivo'"


@prueba
def importar_archivo_demasiado_grande():
    r = subir(b"\0" * (servidor.MAX_BYTES + 1))
    assert r.status_code == 413 and "demasiado grande" in mensaje(r)


# ───────────────────────── /exportar ─────────────────────────

@prueba
def exportar_descarga_el_midi():
    r = cliente.post("/exportar", json={"codigo": HIMNO})
    assert r.status_code == 200 and r.mimetype == "audio/midi"
    assert r.headers["Content-Disposition"] == 'attachment; filename="Himno_de_la_Alegr_a.mid"'
    midi = mido.MidiFile(file=io.BytesIO(r.data))
    assert len(midi.tracks) == 3


@prueba
def exportar_sin_titulo():
    r = cliente.post("/exportar", json={"codigo": "pista a { do4:redonda | }"})
    assert r.headers["Content-Disposition"] == 'attachment; filename="compas.mid"'


@prueba
def exportar_con_errores():
    for codigo in ("pista a { do4 re4 | }", "pista a { do4:negrita }"):
        r = cliente.post("/exportar", json={"codigo": codigo})
        assert r.status_code == 422 and r.get_json()["diagnosticos"][0]["tipo"] == "error"


# ───────────────────────── Editor ─────────────────────────

@prueba
def pagina_principal():
    r = cliente.get("/")
    assert r.status_code == 200 and r.mimetype == "text/html"
    assert b"Comp" in r.data


@prueba
def archivos_fuera_de_web_no_se_sirven():
    for ruta in ("/../README.txt", "/%2e%2e/README.txt", "/compas/servidor.py", "/no_existe.js"):
        assert cliente.get(ruta).status_code == 404, ruta


@prueba
def lista_de_ejemplos():
    datos = cliente.get("/ejemplos").get_json()
    assert [e["nombre"] for e in datos] == ["estrellita", "himno_alegria", "transformaciones"]
    assert datos[1]["codigo"] == HIMNO


@prueba
def rutas_de_la_api_solo_con_post():
    assert cliente.get("/compilar").status_code in (404, 405)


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
