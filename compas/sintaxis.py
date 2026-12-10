"""Análisis léxico y sintáctico: texto Compás -> árbol de ANTLR + diagnósticos.

Los mensajes de ANTLR se traducen al español y los nombres internos de los
tokens (ALTURA, ID, ...) se reemplazan por descripciones para el usuario.
"""
import re

from antlr4 import CommonTokenStream, InputStream
from antlr4.error.ErrorListener import ErrorListener

from .diagnosticos import ERROR, Diagnostico
from .teoria import normalizar
from .generado.CompasLexer import CompasLexer
from .generado.CompasParser import CompasParser

NOMBRES_TOKENS = {
    "ALTURA": "una nota (p. ej. do4)",
    "TONICA": "una tónica (p. ej. sol, fa#)",
    "NUM": "un número",
    "CADENA": 'un texto entre comillas',
    "ID": "un nombre",
    "<EOF>": "el fin del archivo",
}

_TRADUCCIONES = [
    (re.compile(r"^token recognition error at: '(.*)'$", re.S),
     lambda m: f"carácter no reconocido: '{m[1]}'"),
    (re.compile(r"^mismatched input (.*) expecting (.*)$", re.S),
     lambda m: f"se encontró {m[1]}, pero se esperaba {m[2]}"),
    (re.compile(r"^extraneous input (.*) expecting (.*)$", re.S),
     lambda m: f"sobra {m[1]}; se esperaba {m[2]}"),
    (re.compile(r"^missing (.*) at (.*)$", re.S),
     lambda m: f"falta {m[1]} antes de {m[2]}"),
    (re.compile(r"^no viable alternative at input (.*)$", re.S),
     lambda m: f"instrucción no reconocida en {m[1]}"),
]


MAX_OPCIONES = 6


def _sin_tildes(texto):
    return texto.translate(str.maketrans("áéíóú", "aeiou"))


def _conjunto_legible(texto):
    """"{'}', 'dinamica', 'dinámica', ...}" -> "uno de: '}', 'dinámica', ... (N opciones)"."""
    opciones = [o.strip() for o in texto[1:-1].split(",")]
    # 'dinamica' y 'dinámica' son la misma palabra clave: se muestra solo la versión con tilde.
    con_tilde = {_sin_tildes(o) for o in opciones if _sin_tildes(o) != o}
    opciones = [o for o in opciones if o not in con_tilde]
    if len(opciones) > MAX_OPCIONES:
        return f"uno de: {', '.join(opciones[:MAX_OPCIONES])}, … ({len(opciones)} opciones)"
    return "uno de: " + ", ".join(opciones)


def _nombres_legibles(texto):
    texto = re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m[1], 16)), texto)
    texto = texto.replace("'<EOF>'", "<EOF>")
    for interno, legible in NOMBRES_TOKENS.items():
        texto = re.sub(rf"(?<![\w']){re.escape(interno)}(?![\w'])", legible, texto)
    if texto.startswith("{") and texto.endswith("}"):
        texto = _conjunto_legible(texto)
    return texto


def traducir(mensaje):
    for patron, armar in _TRADUCCIONES:
        m = patron.match(mensaje)
        if m:
            partes = [m[0]] + [_nombres_legibles(g) for g in m.groups()]
            if partes[1] == NOMBRES_TOKENS["<EOF>"] and "'}'" in partes[-1]:
                return "el archivo terminó sin cerrar un bloque: falta '}'"
            return armar(partes)
    return mensaje


class RecolectorErrores(ErrorListener):
    def __init__(self):
        self.diagnosticos = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        longitud = 1
        mensaje = traducir(msg)
        if offendingSymbol is not None and offendingSymbol.text not in (None, "<EOF>"):
            longitud = max(1, len(offendingSymbol.text))
            if offendingSymbol.type == CompasLexer.TONICA:
                mensaje += (f" ('{offendingSymbol.text}' es un nombre de nota y no puede "
                            "usarse como nombre)")
        self.diagnosticos.append(Diagnostico(ERROR, mensaje, line, column + 1, longitud))


def es_nombre_valido(nombre):
    """True si `nombre` sirve como nombre de pista o de patrón: un solo token ID
    (no es palabra clave ni nombre de nota)."""
    lexer = CompasLexer(InputStream(nombre))
    lexer.removeErrorListeners()
    tokens = lexer.getAllTokens()
    return len(tokens) == 1 and tokens[0].type == CompasLexer.ID and tokens[0].text == nombre


_LETRAS_PROPIAS = set("áéíóúüñ")


def nombre_valido(texto, respaldo):
    """Convierte un texto cualquiera en un nombre de pista o patrón válido:
    'Mano derecha' -> 'mano_derecha'; 'la' -> 'pista_la'; '' -> respaldo."""
    # Se conservan las letras que Compás admite en nombres (tildes, ñ); las demás
    # letras con diacrítico pierden el diacrítico (è -> e) y el resto se descarta.
    limpio = "".join(c if c in _LETRAS_PROPIAS else normalizar(c) for c in (texto or "").lower())
    limpio = re.sub(r"[\s\-.]+", "_", limpio.strip())
    limpio = re.sub(r"[^a-z0-9_áéíóúüñ]", "", limpio).strip("_")
    if not limpio:
        limpio = respaldo
    if not es_nombre_valido(limpio):
        limpio = f"pista_{limpio}"
    return limpio if es_nombre_valido(limpio) else respaldo


def nombre_sin_repetir(nombre, usados):
    """Agrega _2, _3, ... si el nombre ya está en `usados` (y lo registra)."""
    candidato, i = nombre, 2
    while candidato in usados:
        candidato, i = f"{nombre}_{i}", i + 1
    usados.add(candidato)
    return candidato


def parsear(texto):
    """Devuelve (arbol, diagnosticos). Si hay errores el árbol puede estar incompleto."""
    recolector = RecolectorErrores()

    lexer = CompasLexer(InputStream(texto))
    lexer.removeErrorListeners()
    lexer.addErrorListener(recolector)

    parser = CompasParser(CommonTokenStream(lexer))
    parser.removeErrorListeners()
    parser.addErrorListener(recolector)

    arbol = parser.programa()
    return arbol, recolector.diagnosticos


def arbol_como_texto(arbol, sangria="  "):
    """Árbol sintáctico indentado, útil para depurar y para la presentación."""
    nombres = CompasParser.ruleNames
    lineas = []

    def recorrer(nodo, nivel):
        if nodo.getChildCount() == 0:
            lineas.append(f"{sangria * nivel}{nodo.getText()!r}")
            return
        nombre = nombres[nodo.getRuleIndex()]
        etiqueta = type(nodo).__name__.removesuffix("Context")
        if etiqueta.lower() != nombre.lower():
            nombre += f" ({etiqueta})"
        lineas.append(f"{sangria * nivel}{nombre}")
        for hijo in nodo.getChildren():
            recorrer(hijo, nivel + 1)

    recorrer(arbol, 0)
    return "\n".join(lineas)
