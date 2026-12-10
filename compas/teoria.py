"""Constantes y utilidades de teoría musical compartidas por todas las etapas.

Unidad de tiempo: ticks, con PPQ (ticks por negra) = 480, como en MIDI.
Así el puntillo de cualquier figura da un número entero de ticks
(semicorchea con puntillo = 180) y quedan libres los tresillos (negra = 3 x 160).
"""
import re
import unicodedata

PPQ = 480

FIGURAS = {
    "redonda": 4 * PPQ,
    "blanca": 2 * PPQ,
    "negra": PPQ,
    "corchea": PPQ // 2,
    "semicorchea": PPQ // 4,
}

FIGURA_POR_DEFECTO = "negra"


def duracion_figura(figura, puntillo=False):
    ticks = FIGURAS[figura]
    return ticks * 3 // 2 if puntillo else ticks


# ───────────────────────── Alturas ─────────────────────────

SEMITONOS = {"do": 0, "re": 2, "mi": 4, "fa": 5, "sol": 7, "la": 9, "si": 11}
ALTERACIONES = {"": 0, "#": 1, "b": -1}

NOMBRES_SOSTENIDOS = ["do", "do#", "re", "re#", "mi", "fa", "fa#", "sol", "sol#", "la", "la#", "si"]
NOMBRES_BEMOLES = ["do", "reb", "re", "mib", "mi", "fa", "solb", "sol", "lab", "la", "sib", "si"]

_RE_ALTURA = re.compile(r"^(do|re|mi|fa|sol|la|si)([#b]?)(\d)?$")


def clase_de_altura(tonica):
    """'fa#' -> 6, 'sib' -> 10."""
    m = _RE_ALTURA.match(tonica)
    if not m or m[3] is not None:
        raise ValueError(f"tónica inválida: {tonica!r}")
    return (SEMITONOS[m[1]] + ALTERACIONES[m[2]]) % 12


def altura_midi(texto):
    """'do4' -> 60, 'fa#3' -> 54, 'sib2' -> 46. La octava 4 es la central."""
    m = _RE_ALTURA.match(texto)
    if not m or m[3] is None:
        raise ValueError(f"nota inválida: {texto!r}")
    return (int(m[3]) + 1) * 12 + SEMITONOS[m[1]] + ALTERACIONES[m[2]]


def nombre_nota(midi, bemoles=False):
    """60 -> 'do4'; 61 -> 'do#4' o 'reb4' según la tonalidad."""
    nombres = NOMBRES_BEMOLES if bemoles else NOMBRES_SOSTENIDOS
    return f"{nombres[midi % 12]}{midi // 12 - 1}"


# ───────────────────────── Tonalidades ─────────────────────────

ESCALAS = {
    "mayor": [0, 2, 4, 5, 7, 9, 11],
    "menor": [0, 2, 3, 5, 7, 8, 10, 11],   # menor natural + sensible (menor armónica)
}

_MAYORES_CON_BEMOLES = {"fa", "sib", "mib", "lab", "reb", "solb", "dob"}
_MENORES_CON_BEMOLES = {"re", "sol", "do", "fa", "sib", "mib", "lab"}


def usa_bemoles(tonica, modo):
    return tonica in (_MAYORES_CON_BEMOLES if modo == "mayor" else _MENORES_CON_BEMOLES)


def armadura(tonica, modo):
    """Alteraciones de la armadura: positivo = sostenidos, negativo = bemoles.
    'sol mayor' -> 1, 'fa mayor' -> -1, 're menor' -> -1, 'do# mayor' -> 7.
    Las tonalidades que no caben en ±7 se escriben con la enarmónica ('re# mayor' -> -3)."""
    mayor = clase_de_altura(tonica) if modo == "mayor" else (clase_de_altura(tonica) + 3) % 12
    quintas = mayor * 7 % 12          # 0..11 sostenidos, contando por quintas desde do
    if quintas and (quintas > 7 or usa_bemoles(tonica, modo) or tonica.endswith("b")):
        quintas -= 12
    return quintas


def notas_de_la_escala(tonica, modo):
    base = clase_de_altura(tonica)
    return {(base + i) % 12 for i in ESCALAS[modo]}


# ───────────────────────── Intensidades ─────────────────────────

DINAMICAS = {"ppp": 16, "pp": 33, "p": 49, "mp": 64, "mf": 80, "f": 96, "ff": 112, "fff": 126}
DINAMICA_POR_DEFECTO = "mf"

ACENTOS = {">": 20, "^": 30}


def limitar_velocidad(v):
    return max(1, min(127, round(v)))


def dinamica_mas_cercana(velocidad):
    return min(DINAMICAS, key=lambda d: abs(DINAMICAS[d] - velocidad))


# ───────────────────────── Instrumentos ─────────────────────────
# nombre -> (programa General MIDI, nota más grave, nota más aguda)

INSTRUMENTOS = {
    "piano": (0, 21, 108),
    "marimba": (12, 53, 96),
    "organo": (19, 36, 96),
    "guitarra": (24, 40, 88),
    "bajo": (33, 28, 67),
    "violin": (40, 55, 103),
    "viola": (41, 48, 91),
    "violonchelo": (42, 36, 76),
    "contrabajo": (43, 28, 67),
    "coro": (52, 48, 84),
    "trompeta": (56, 54, 86),
    "trombon": (57, 40, 77),
    "saxofon": (65, 49, 81),
    "oboe": (68, 58, 91),
    "clarinete": (71, 50, 94),
    "flauta": (73, 60, 96),
}
INSTRUMENTO_POR_DEFECTO = "piano"


def normalizar(nombre):
    """'Violín' -> 'violin'. Se usa para comparar nombres de instrumento."""
    sin_tildes = unicodedata.normalize("NFD", nombre)
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn").lower()


# Programas General MIDI (0..127) -> instrumento de Compás, por familias: el primero
# de cada par es el primer programa del rango.
_POR_PROGRAMA = [
    (0, "piano"), (8, "marimba"), (16, "organo"), (24, "guitarra"), (32, "bajo"),
    (40, "violin"), (41, "viola"), (42, "violonchelo"), (43, "contrabajo"),
    (44, "violin"),                        # trémolo, pizzicato, arpa, timbales, ensambles
    (52, "coro"), (55, "piano"),           # coros; golpe de orquesta
    (56, "trompeta"), (57, "trombon"), (59, "trompeta"), (60, "trombon"), (61, "trompeta"),
    (64, "saxofon"), (68, "oboe"), (70, "clarinete"),   # fagot -> clarinete
    (72, "flauta"),                        # flautas y silbatos
    (80, "flauta"), (88, "organo"),        # sintetizador solista; colchones
    (96, "piano"),                         # efectos
    (104, "guitarra"), (108, "marimba"), (109, "oboe"), (110, "violin"), (111, "oboe"),
    (112, "marimba"),                      # percusión afinada
    (120, "piano"),                        # efectos de sonido
]


def instrumento_por_programa(programa):
    """Instrumento de Compás para un programa General MIDI (para importar)."""
    for inicio, nombre in reversed(_POR_PROGRAMA):
        if programa >= inicio:
            return nombre
    return INSTRUMENTO_POR_DEFECTO
