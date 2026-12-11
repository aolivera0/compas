"""Servidor web (Flask) del editor con piano roll.

    python -m compas servidor [--puerto 5000] [--depurar]

Rutas (formato en docs/formato_json.md):

    GET  /            web/index.html (o una página de espera si el editor no existe aún)
    GET  /<archivo>   archivos de web/ (js, css, vendor/...)
    GET  /ejemplos    [{nombre, codigo}] de ejemplos/*.cps, para el menú del editor
    POST /compilar    {codigo}                   -> {config, pistas, diagnosticos}
    POST /generar     {config, pistas, opciones} -> {codigo}
    POST /importar    archivo .mid (multipart)   -> {codigo, config, pistas, diagnosticos}
    POST /exportar    {codigo}                   -> archivo .mid

Errores del usuario (código con errores, MIDI dañado) no son errores HTTP: se responde
200 con los diagnósticos, para que el editor los muestre. Solo una petición mal
formada (sin JSON, sin archivo, valores imposibles) responde 400, y /exportar responde
422 si el código tiene errores (no hay MIDI que entregar).
"""
import re
from pathlib import Path

from flask import Flask, Response, jsonify, request, send_from_directory

from .diagnosticos import ERROR, Diagnostico, hay_errores
from .generador import generar
from .ir import Pieza
from .midi_entrada import desde_bytes
from .midi_salida import a_bytes
from .procesar import procesar

WEB = Path(__file__).resolve().parent.parent / "web"
EJEMPLOS = Path(__file__).resolve().parent.parent / "ejemplos"
MAX_BYTES = 5 * 1024 * 1024          # código o MIDI de hasta 5 MB

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES
app.json.ensure_ascii = False
app.json.sort_keys = False


class PeticionInvalida(Exception):
    """La petición no tiene la forma que espera la ruta (responde 400)."""


@app.errorhandler(PeticionInvalida)
def _peticion_invalida(e):
    return jsonify(diagnosticos=[Diagnostico(ERROR, str(e)).a_json()]), 400


@app.errorhandler(413)
def _demasiado_grande(_):
    mensaje = f"el archivo es demasiado grande (máximo {MAX_BYTES // (1024 * 1024)} MB)"
    return jsonify(diagnosticos=[Diagnostico(ERROR, mensaje).a_json()]), 413


def _diagnosticos(lista):
    return [d.a_json() for d in lista]


def _json_con(campo, tipo):
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict) or not isinstance(datos.get(campo), tipo):
        raise PeticionInvalida(f"se esperaba un JSON con el campo '{campo}'")
    return datos


def _respuesta_pieza(pieza, diagnosticos, **extra):
    """pieza + diagnósticos; sin pieza (errores de sintaxis) solo los diagnósticos."""
    cuerpo = dict(extra)
    if pieza is not None:
        cuerpo.update(pieza.a_json())
    cuerpo["diagnosticos"] = _diagnosticos(diagnosticos)
    return jsonify(cuerpo)


def _opciones(fuente, patrones_por_defecto):
    """Opciones del generador desde un dict (JSON) o un formulario."""
    intensidad = fuente.get("intensidad", "legible")
    if intensidad not in ("legible", "exacta"):
        raise PeticionInvalida("'intensidad' debe ser 'legible' o 'exacta'")
    patrones = fuente.get("patrones", patrones_por_defecto)
    if isinstance(patrones, str):
        patrones = patrones.lower() in ("1", "true", "si", "sí")
    return {"detectar_patrones": bool(patrones), "intensidad": intensidad}


# ───────────────────────── Editor ─────────────────────────

_ESPERA = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Compás</title></head>
<body style="font-family: sans-serif; max-width: 40em; margin: 3em auto">
<h1>Compás</h1>
<p>El servidor funciona, pero el editor web todavía no existe (<code>web/index.html</code>).</p>
<p>Rutas disponibles: <code>POST /compilar</code>, <code>POST /generar</code>,
<code>POST /importar</code>, <code>POST /exportar</code>
(ver <code>docs/formato_json.md</code>).</p>
</body></html>
"""


@app.get("/")
def inicio():
    if (WEB / "index.html").is_file():
        return send_from_directory(WEB, "index.html")
    return Response(_ESPERA, mimetype="text/html")


@app.get("/ejemplos")
def ejemplos():
    """Los programas de ejemplos/*.cps, para el menú del editor: [{nombre, codigo}]."""
    return jsonify([{"nombre": ruta.stem, "codigo": ruta.read_text(encoding="utf-8")}
                    for ruta in sorted(EJEMPLOS.glob("*.cps"))])


@app.get("/<path:archivo>")
def archivo_web(archivo):
    return send_from_directory(WEB, archivo)     # 404 si no existe; no sale de web/


# ───────────────────────── API ─────────────────────────

@app.post("/compilar")
def compilar():
    """Código -> pieza (con el origen de cada nota en el código) + diagnósticos."""
    pieza, diagnosticos = procesar(_json_con("codigo", str)["codigo"])
    return _respuesta_pieza(pieza, diagnosticos)


def _validar_pieza(datos):
    """Revisa lo que Pieza.desde_json no revisa y que haría fallar al generador."""
    pistas = datos.get("pistas")
    if not isinstance(pistas, list):
        raise PeticionInvalida("se esperaba un JSON con el campo 'pistas'")
    config = datos.get("config", {})
    if not isinstance(config, dict):
        raise PeticionInvalida("'config' debe ser un objeto")
    tempo = config.get("tempo", 100)
    if not isinstance(tempo, int) or tempo <= 0:
        raise PeticionInvalida("'tempo' debe ser un entero positivo")
    compas = config.get("compas", [4, 4])
    if not (isinstance(compas, list) and len(compas) == 2 and
            all(isinstance(x, int) and x > 0 for x in compas)):
        raise PeticionInvalida("'compas' debe ser [numerador, denominador]")
    if not re.fullmatch(r"(do|re|mi|fa|sol|la|si)[#b]? (mayor|menor)",
                        str(config.get("tonalidad", "do mayor"))):
        raise PeticionInvalida("'tonalidad' debe ser como \"sol mayor\" o \"fa# menor\"")
    for p, pista in enumerate(pistas):
        if not isinstance(pista, dict) or not isinstance(pista.get("nombre"), str):
            raise PeticionInvalida(f"la pista {p + 1} no tiene 'nombre'")
        for n, nota in enumerate(pista.get("notas", [])):
            donde = f"pista '{pista['nombre']}', nota {n + 1}"
            if not isinstance(nota, dict):
                raise PeticionInvalida(f"{donde}: debe ser un objeto")
            for campo, minimo, maximo in (("inicio", 0, None), ("duracion", 1, None),
                                          ("altura", 0, 127), ("velocidad", 1, 127)):
                valor = nota.get(campo, 80 if campo == "velocidad" else None)
                if not isinstance(valor, int) or isinstance(valor, bool) or valor < minimo or \
                        (maximo is not None and valor > maximo):
                    rango = f"de {minimo} a {maximo}" if maximo is not None else f"desde {minimo}"
                    raise PeticionInvalida(f"{donde}: '{campo}' debe ser un entero {rango}")


@app.post("/generar")
def generar_codigo():
    """Pieza (del piano roll) -> código. Opciones: "patrones" (por defecto no) e
    "intensidad" ("legible" por defecto, o "exacta" para conservar cada velocidad)."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise PeticionInvalida("se esperaba la pieza en JSON: {config, pistas}")
    _validar_pieza(datos)
    for pista in datos["pistas"]:          # el origen en el código no le sirve al generador
        for nota in pista.get("notas", []):
            nota.pop("origen", None)
    opciones = _opciones(datos.get("opciones", {}) or {}, patrones_por_defecto=False)
    return jsonify(codigo=generar(Pieza.desde_json(datos), **opciones))


@app.post("/importar")
def importar_midi():
    """Archivo .mid (campo 'archivo') -> código generado + la pieza compilada de ese
    código (así cada nota trae su origen) + diagnósticos de la importación y del código.
    Opciones del formulario: patrones (por defecto sí) e intensidad."""
    archivo = request.files.get("archivo")
    if archivo is None:
        raise PeticionInvalida("se esperaba un archivo .mid en el campo 'archivo'")
    opciones = _opciones(request.form, patrones_por_defecto=True)
    importada, diagnosticos = desde_bytes(archivo.read())
    if importada is None:
        return _respuesta_pieza(None, diagnosticos)
    codigo = generar(importada, **opciones)
    pieza, del_codigo = procesar(codigo)
    return _respuesta_pieza(pieza, diagnosticos + del_codigo, codigo=codigo)


def _nombre_archivo(pieza):
    titulo = pieza.config.titulo or "compas"
    limpio = re.sub(r"[^\w\-]+", "_", titulo, flags=re.ASCII).strip("_")
    return (limpio or "compas") + ".mid"


@app.post("/exportar")
def exportar_midi():
    """Código -> archivo .mid para descargar. Con errores: 422 y los diagnósticos."""
    pieza, diagnosticos = procesar(_json_con("codigo", str)["codigo"])
    if pieza is None or hay_errores(diagnosticos):
        return jsonify(diagnosticos=_diagnosticos(diagnosticos)), 422
    datos, _ = a_bytes(pieza)
    return Response(datos, mimetype="audio/midi", headers={
        "Content-Disposition": f'attachment; filename="{_nombre_archivo(pieza)}"'})
