"""Generador de código: IR -> texto Compás (lo usan el importador y el piano roll).

Pasos para cada pista de la IR:
1. Agrupar las notas con el mismo inicio y la misma duración en acordes (eventos).
2. Separar en voces: en Compás una pista es una sucesión de notas, acordes y
   silencios, así que los eventos que se pisan van a voces distintas, y cada voz
   extra se escribe como otra pista con el mismo instrumento.
3. Rellenar los huecos con silencios, partidos en las barras de compás.
4. Cortar la voz en tramos que terminan en una barra. Una nota que cruza la barra
   no se parte (una ligadura en Compás une duraciones de una misma nota): el tramo
   abarca varios compases y esa barra no se escribe, cosa que el analizador acepta.
5. Duraciones -> figuras con puntillo y ligaduras (`descomponer`). La duración se
   omite cuando es igual a la heredada.
6. Intensidad: una `dinámica` por tramo según la mediana de las velocidades, más
   acentos (modo legible) o acentos y `@n` para reproducir cada velocidad (modo exacto).
   Donde las velocidades suben o bajan poco a poco a lo largo de varios tramos, un
   `crescendo X { ... }` o `diminuendo X { ... }` las describe mejor (`_gradual`).
7. Opcional: tramos repetidos -> patrones (`patrón`), y repeticiones seguidas ->
   `repetir`. Los compases de silencio seguidos van juntos en
   `repetir n { silencio:redonda | }` (no son patrones: no tienen notas).

El código generado vuelve a dar las mismas notas (mismos tiempos y alturas; en
modo exacto también las mismas velocidades): lo comprueba pruebas/probar_generador.py.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import floor
from statistics import median

from .ir import Nota
from .sintaxis import nombre_sin_repetir, nombre_valido
from .teoria import (ACENTOS, DINAMICA_POR_DEFECTO, DINAMICAS, FIGURA_POR_DEFECTO, FIGURAS,
                     INSTRUMENTO_POR_DEFECTO, INSTRUMENTOS, NOMBRES_BEMOLES, NOMBRES_SOSTENIDOS,
                     PPQ, clase_de_altura, dinamica_mas_cercana, duracion_figura,
                     limitar_velocidad, normalizar, usa_bemoles)

# ticks -> texto de la figura: 1920 'redonda', 720 'negra.', 180 'semicorchea.', ...
VALORES = {duracion_figura(f, p): f + ("." if p else "")
           for f in FIGURAS for p in (False, True)}
REDONDA = FIGURAS["redonda"]
REDONDA_CON_PUNTILLO = duracion_figura("redonda", True)
NEGRA = duracion_figura(FIGURA_POR_DEFECTO)
SEMICORCHEA = FIGURAS["semicorchea"]
ALTURA_MINIMA = 12          # do0: Compás escribe la octava con una sola cifra (0..9)

MAX_COMPASES_PATRON = 8     # largo máximo de un patrón, en tramos (normalmente compases)
MIN_NOTAS_PATRON = 2        # notas o acordes que debe tener un patrón
MIN_AHORRO_PATRON = 4       # tokens que se dejan de escribir al usar el patrón
MAX_TRAMOS_GRADUAL = 8      # largo máximo de un crescendo o diminuendo, en tramos
MIN_NOTAS_GRADUAL = 3       # notas o acordes que debe tener
TOLERANCIA_LEGIBLE = 6      # error de velocidad que se acepta en modo legible


# ───────────────────────── Duraciones ─────────────────────────

@lru_cache(maxsize=None)
def descomponer(ticks):
    """Duración -> tupla de figuras (en ticks, de mayor a menor) que suman `ticks`,
    o None si no se puede escribir. 1440 -> (1440,) 'blanca.'; 1680 -> (1440, 240)
    'blanca.~corchea'; 4800 -> (1920, 1920, 960). Se puede todo múltiplo de 60 desde 120."""
    if ticks in VALORES:
        return (ticks,)
    if ticks < SEMICORCHEA or ticks % 60:
        return None
    return _ligadas(ticks)


@lru_cache(maxsize=None)
def _ligadas(ticks):
    """Como descomponer, pero sin redonda con puntillo (solo se usa como figura sola)."""
    if ticks in VALORES and ticks != REDONDA_CON_PUNTILLO:
        return (ticks,)
    if ticks > REDONDA:                        # las notas largas, con redondas ligadas
        resto = _ligadas(ticks - REDONDA)
        if resto:
            return (REDONDA,) + resto
    return _menos_figuras(ticks)


@lru_cache(maxsize=None)
def _menos_figuras(ticks):
    """La suma con menos figuras (sin redonda con puntillo); a igual cantidad, la que
    empieza con las figuras más largas."""
    if ticks == 0:
        return ()
    mejor = None
    for valor in sorted(VALORES, reverse=True):
        if valor > ticks or valor == REDONDA_CON_PUNTILLO:
            continue
        resto = _menos_figuras(ticks - valor)
        if resto is None:
            continue
        candidata = tuple(sorted((valor,) + resto, reverse=True))
        if mejor is None or (len(candidata), [-x for x in candidata]) < \
                            (len(mejor), [-x for x in mejor]):
            mejor = candidata
    return mejor


def texto_duracion(figuras):
    """(960, 480) -> ':blanca~negra'."""
    return ":" + "~".join(VALORES[f] for f in figuras)


# ───────────────────────── Alturas ─────────────────────────

def nombrador(tonica, modo):
    """Función altura MIDI -> nombre de nota según la tonalidad: con bemoles en las
    tonalidades de bemoles, salvo la sensible de las menores (do# en re menor)."""
    bemoles = usa_bemoles(tonica, modo)
    sensible = (clase_de_altura(tonica) + 11) % 12 if modo == "menor" else None

    def nombrar(altura):
        clase = altura % 12
        nombres = NOMBRES_BEMOLES if bemoles and clase != sensible else NOMBRES_SOSTENIDOS
        return f"{nombres[clase]}{altura // 12 - 1}"
    return nombrar


# ───────────────────────── Intensidades ─────────────────────────

def marca(velocidad, base, intensidad):
    """Lo que hay que escribir después de la nota para obtener `velocidad` sobre la
    dinámica `base`: '', '>', '^' o '@n' (este último solo en modo exacto)."""
    opciones = [("", base)] + [(s, limitar_velocidad(base + extra)) for s, extra in ACENTOS.items()]
    if intensidad == "exacta":
        for simbolo, valor in opciones:
            if valor == velocidad:
                return simbolo
        return f"@{velocidad}"
    # Legible: el acento más cercano; en empate, sin acento.
    return min(opciones, key=lambda o: abs(o[1] - velocidad))[0]


def elegir_dinamica(velocidades, actual, intensidad):
    """Dinámica de un tramo. Se mantiene la actual mientras sirva, para no llenar el
    código de cambios de dinámica."""
    if not velocidades:
        return actual
    mediana = median(velocidades)
    if intensidad == "exacta":
        # La que obliga a escribir menos '@n'; en empate, la actual o la más cercana.
        def costo(d):
            return sum(marca(v, DINAMICAS[d], "exacta").startswith("@") for v in velocidades)
        menor = min(costo(d) for d in DINAMICAS)
        candidatas = [d for d in DINAMICAS if costo(d) == menor]
        if actual in candidatas:
            return actual
        return min(candidatas, key=lambda d: abs(DINAMICAS[d] - mediana))
    if abs(DINAMICAS[actual] - mediana) <= 8:
        return actual
    return dinamica_mas_cercana(mediana)


def _medir(velocidad, base, intensidad):
    """(marca, error): lo que se escribe para `velocidad` sobre `base` y cuánto se aleja
    la velocidad que resulta (en modo exacto el error es 0: si hace falta, '@n')."""
    simbolo = marca(velocidad, base, intensidad)
    if simbolo.startswith("@"):
        return simbolo, 0
    return simbolo, abs(limitar_velocidad(base + ACENTOS.get(simbolo, 0)) - velocidad)


@dataclass
class _Costo:
    """Cómo queda un trozo de voz escrito de una manera: lo que se aleja de las
    velocidades reales y cuántas marcas lleva."""
    error: int = 0              # mayor diferencia de velocidad (modo legible)
    arrobas: int = 0            # '@n' (modo exacto)
    acentos: int = 0
    lineas: int = 0             # `dinámica`, `crescendo` o `diminuendo`
    notas: int = 0
    limpias: int = 0            # notas sin marca: su velocidad es la base

    def sumar(self, velocidad, base, intensidad):
        simbolo, error = _medir(velocidad, base, intensidad)
        self.error = max(self.error, error)
        self.notas += 1
        self.limpias += simbolo == ""
        self.arrobas += simbolo.startswith("@")
        self.acentos += simbolo in ACENTOS


def _bases_graduales(grupos, v0, v1):
    """Base de cada evento dentro de `crescendo`/`diminuendo` (la misma cuenta que el
    constructor): v0 + (v1 - v0) * t / D, redondeada; t relativo al bloque."""
    inicio = grupos[0][0].inicio
    total = grupos[-1][-1].fin - inicio
    return [[floor(v0 + (v1 - v0) * (e.inicio - inicio) / total + 0.5) for e in g]
            for g in grupos]


def _costo_por_tramos(grupos, actual, intensidad):
    """Costo de escribir los tramos como siempre: una dinámica por tramo."""
    costo = _Costo()
    for grupo in grupos:
        dinamica = elegir_dinamica([n.velocidad for e in grupo for n in e.notas], actual,
                                   intensidad)
        costo.lineas += dinamica != actual
        actual = dinamica
        for e in grupo:
            for n in e.notas:
                costo.sumar(n.velocidad, DINAMICAS[dinamica], intensidad)
    return costo


def _costo_gradual(grupos, d0, d1, actual, intensidad):
    """Costo de escribir los tramos dentro de `crescendo d1` (o `diminuendo`) desde d0,
    o None si se aleja demasiado (modo legible). Corta en cuanto falla."""
    costo = _Costo(lineas=1 + (d0 != actual))
    for grupo, bases in zip(grupos, _bases_graduales(grupos, DINAMICAS[d0], DINAMICAS[d1])):
        for e, base in zip(grupo, bases):
            for n in e.notas:
                costo.sumar(n.velocidad, base, intensidad)
                if costo.error > TOLERANCIA_LEGIBLE:
                    return None
    return costo


def _tendencia(grupos):
    """Promedio de velocidad de la segunda mitad del trozo menos el de la primera."""
    inicio, fin = grupos[0][0].inicio, grupos[-1][-1].fin
    mitad = (inicio + fin) / 2
    antes = [n.velocidad for g in grupos for e in g for n in e.notas if e.inicio < mitad]
    despues = [n.velocidad for g in grupos for e in g for n in e.notas if e.inicio >= mitad]
    if not antes or not despues:
        return 0
    return sum(despues) / len(despues) - sum(antes) / len(antes)


def _gradual(grupos, actual, intensidad):
    """Busca un crescendo o diminuendo que empiece en el primer tramo de `grupos`.

    Devuelve (largo en tramos, d0, d1, marcas que ahorra) o None. Se acepta si escribe las velocidades
    mejor que una dinámica por tramo: en modo exacto, con menos marcas ('@n' y líneas
    de dinámica); en modo legible, sin pasar la tolerancia, sin más acentos y donde las
    dinámicas por tramo se alejan de las velocidades, cambian más de una vez o, con las
    mismas líneas, quedan más lejos que el crescendo. Siempre,
    las velocidades tienen que ir hacia la dinámica final (`_tendencia`). Entre varios
    largos posibles, el que más marcas ahorra (modo exacto) y luego el mayor.
    """
    mejor = None
    for largo in range(1, MAX_TRAMOS_GRADUAL + 1):
        sub = grupos[:largo]
        if len(sub) < largo:
            break
        velocidades = [n.velocidad for g in sub for e in g for n in e.notas]
        if sum(1 for g in sub for e in g if e.notas) < MIN_NOTAS_GRADUAL or \
                max(velocidades) - min(velocidades) < 8:
            continue                    # muy corto o plano
        por_tramos = _costo_por_tramos(sub, actual, intensidad)
        tendencia = _tendencia(sub)
        elegido = None
        for d0 in DINAMICAS:
            for d1 in DINAMICAS:
                # Las velocidades tienen que ir de verdad hacia d1: la segunda mitad,
                # al menos un cuarto del cambio más arriba (o más abajo) que la primera.
                cambio = DINAMICAS[d1] - DINAMICAS[d0]
                if d1 == d0 or tendencia * cambio <= 0 or abs(tendencia) < abs(cambio) / 4:
                    continue
                costo = _costo_gradual(sub, d0, d1, actual, intensidad)
                # Al menos la mitad de las notas siguen la rampa sin marcas: si no, el
                # crescendo solo estaría acertando por casualidad con acentos.
                if costo is None or 2 * costo.limpias < costo.notas:
                    continue
                if intensidad == "exacta":
                    # Marcas que se ahorran (y, en empate, acentos).
                    puntos = ((por_tramos.arrobas + por_tramos.lineas) -
                              (costo.arrobas + costo.lineas), por_tramos.acentos - costo.acentos)
                    if puntos <= (0, 0):
                        continue
                else:
                    mejora = por_tramos.error > TOLERANCIA_LEGIBLE or por_tramos.lineas >= 2 or \
                        (costo.lineas <= por_tramos.lineas and costo.error < por_tramos.error)
                    if costo.acentos > por_tramos.acentos or not mejora:
                        continue
                    puntos = (0, -costo.lineas, -costo.acentos, -costo.error)
                if elegido is None or puntos > elegido[0]:
                    elegido = (puntos, d0, d1)
        if elegido and (mejor is None or (elegido[0][0], largo) > (mejor[0][0], mejor[1])):
            mejor = (elegido[0], largo, elegido[1], elegido[2])
    return mejor and (mejor[1], mejor[2], mejor[3], mejor[0][0])


# ───────────────────────── Voces y tramos ─────────────────────────

@dataclass(frozen=True)
class _Evento:
    """Una nota, un acorde (varias notas) o un silencio (sin notas)."""
    inicio: int
    duracion: int
    notas: tuple = ()

    @property
    def fin(self):
        return self.inicio + self.duracion


def separar_voces(notas):
    """Notas -> voces: listas de eventos que no se pisan. Las notas con el mismo inicio y
    duración forman un acorde. Cada evento va a la primera voz que ya terminó (es el
    mínimo de voces posible)."""
    grupos = defaultdict(dict)              # (inicio, duración) -> {altura: Nota}
    for n in notas:
        grupo = grupos[(n.inicio, n.duracion)]
        if n.altura not in grupo or grupo[n.altura].velocidad < n.velocidad:
            grupo[n.altura] = n             # nota repetida en el acorde: una sola
    voces = []
    for (inicio, duracion), grupo in sorted(grupos.items()):
        evento = _Evento(inicio, duracion, tuple(sorted(grupo.values(), key=lambda n: n.altura)))
        for voz in voces:
            if voz[-1].fin <= inicio:
                voz.append(evento)
                break
        else:
            voces.append([evento])
    return voces


def _silencios(desde, hasta, compas):
    """Silencio de `desde` a `hasta`, partido en las barras cuando las partes se pueden
    escribir."""
    piezas, inicio = [], desde
    for barra in range((desde // compas + 1) * compas, hasta, compas):
        if descomponer(barra - inicio) and descomponer(hasta - barra):
            piezas.append(_Evento(inicio, barra - inicio))
            inicio = barra
    piezas.append(_Evento(inicio, hasta - inicio))
    return piezas


def linea_de_tiempo(voz, duracion, compas):
    """Eventos de una voz con los silencios que faltan, desde 0 hasta `duracion`."""
    eventos, ahora = [], 0
    for evento in voz:
        if evento.inicio > ahora:
            eventos += _silencios(ahora, evento.inicio, compas)
        eventos.append(evento)
        ahora = evento.fin
    if duracion > ahora:
        eventos += _silencios(ahora, duracion, compas)
    return eventos


def tramos(eventos, compas):
    """Corta la línea de tiempo después de cada evento que termina en una barra."""
    resultado, actual = [], []
    for evento in eventos:
        actual.append(evento)
        if evento.fin % compas == 0:
            resultado.append(actual)
            actual = []
    if actual:
        resultado.append(actual)
    return resultado


# ───────────────────────── Tokens ─────────────────────────
# Un token es una tupla que no depende de la figura heredada (así se pueden comparar
# tramos para encontrar patrones):
#   ("nota", nombre, figuras, marca)
#   ("acorde", ((nombre, marca), ...), figuras, marca)
#   ("silencio", figuras)

def _token(evento, base, intensidad, nombrar):
    figuras = descomponer(evento.duracion)
    if not evento.notas:
        return ("silencio", figuras)
    if len(evento.notas) == 1:
        n = evento.notas[0]
        return ("nota", nombrar(n.altura), figuras, marca(n.velocidad, base, intensidad))
    velocidades = [n.velocidad for n in evento.notas]
    if len(set(velocidades)) == 1 or intensidad != "exacta":
        comun = velocidades[0] if len(set(velocidades)) == 1 else round(sum(velocidades) /
                                                                          len(velocidades))
        notas = tuple((nombrar(n.altura), "") for n in evento.notas)
        return ("acorde", notas, figuras, marca(comun, base, intensidad))
    # Exacto con velocidades distintas: '@n' en cada nota que no tenga la de la dinámica.
    notas = tuple((nombrar(n.altura), "" if n.velocidad == base else f"@{n.velocidad}")
                  for n in evento.notas)
    return ("acorde", notas, figuras, "")


def escribir_tokens(tokens, figura):
    """Tokens -> (texto, figura heredada al terminar). Omite la duración si es una
    sola figura igual a la heredada."""
    partes = []
    for token in tokens:
        figuras = token[1] if token[0] == "silencio" else token[2]
        if len(figuras) == 1 and figuras[0] == figura:
            duracion = ""
        else:
            duracion = texto_duracion(figuras)
            figura = figuras[0]
        if token[0] == "silencio":
            partes.append(f"silencio{duracion}")
        elif token[0] == "nota":
            partes.append(f"{token[1]}{duracion}{token[3]}")
        else:
            notas = " ".join(nombre + m for nombre, m in token[1])
            partes.append(f"[{notas}]{duracion}{token[3]}")
    return " ".join(partes), figura


@dataclass
class _Tramo:
    tokens: tuple
    dinamica: str
    barra: bool                 # termina en una barra de compás
    notas: int                  # notas y acordes (no silencios)
    gradual: bool = False       # está dentro de un crescendo o diminuendo

    @property
    def clave(self):
        return (self.tokens, self.barra)


@dataclass
class _Voz:
    nombre: str
    instrumento: str
    tramos: list
    usos: dict = None           # índice del tramo -> uso de patrón o repetición
    graduales: dict = None      # índice del tramo -> (largo, d0, d1) de un crescendo


# ───────────────────────── Preparación ─────────────────────────

def _a_rejilla(t):
    return floor(t / SEMICORCHEA + Fraction(1, 2)) * SEMICORCHEA


def _preparar(pieza):
    """Notas que se pueden escribir, en ticks de Compás (480 por negra).

    Se omiten las notas por debajo de do0. Si algún tiempo no se puede escribir con
    figuras (no es entero, o deja una duración o un silencio de menos de una
    semicorchea), toda la pieza se ajusta a la rejilla de semicorchea.
    Devuelve (notas por pista, duración por pista, ticks por compás, avisos).
    """
    avisos = []
    escala = Fraction(PPQ, pieza.config.ppq or PPQ)
    numerador, denominador = pieza.config.compas
    compas = numerador * PPQ * 4 // denominador
    crudas, duraciones, graves = [], [], 0
    for pista in pieza.pistas:
        notas = []
        for n in pista.notas:
            if n.duracion <= 0:
                continue
            if n.altura < ALTURA_MINIMA:
                graves += 1
                continue
            notas.append((n.inicio * escala, n.fin * escala, n.altura, n.velocidad))
        crudas.append(notas)
        duraciones.append(max([pista.duracion * escala] + [fin for _, fin, _, _ in notas]))
    if graves:
        avisos.append(f"se omitieron {graves} nota(s) por debajo de do0")

    def armar(a_ticks):
        return [[Nota(a_ticks(a), a_ticks(b) - a_ticks(a), altura, v) for a, b, altura, v in notas]
                for notas in crudas]

    def escribible(por_pista, duracion_de):
        return all(descomponer(e.duracion)
                   for notas, d in zip(por_pista, duraciones)
                   for voz in separar_voces(notas)
                   for e in linea_de_tiempo(voz, duracion_de(d), compas))

    enteros = all(t.denominator == 1 for notas in crudas for a, b, _, _ in notas for t in (a, b)) \
        and all(Fraction(d).denominator == 1 for d in duraciones)
    if enteros:
        por_pista = armar(int)
        if escribible(por_pista, int):
            return por_pista, [int(d) for d in duraciones], compas, avisos

    # Ajuste a la rejilla de semicorchea; una nota nunca queda más corta que una semicorchea.
    por_pista, ajustadas = [], 0
    for notas in crudas:
        nuevas = []
        for a, b, altura, v in notas:
            inicio = _a_rejilla(a)
            fin = max(_a_rejilla(b), inicio + SEMICORCHEA)
            ajustadas += (inicio, fin) != (a, b)
            nuevas.append(Nota(inicio, fin - inicio, altura, v))
        por_pista.append(nuevas)
    duraciones = [max([_a_rejilla(d)] + [n.fin for n in notas])
                  for d, notas in zip(duraciones, por_pista)]
    avisos.append(f"se ajustaron {ajustadas} nota(s) a la rejilla de semicorchea")
    return por_pista, duraciones, compas, avisos


# ───────────────────────── Patrones ─────────────────────────

def _buscar_patrones(voces):
    """Elige secuencias de tramos repetidas (en cualquier voz) que conviene escribir una
    sola vez. En cada paso toma la que más texto ahorra, sin solaparse con las ya
    elegidas; en empate, la más larga. Devuelve [(clave, largo, [(voz, índice), ...])].

    Ahorro: una secuencia de t tokens que aparece k veces se escribe t·k veces sin
    patrón y t + k con él (la definición y un nombre por uso)."""
    ids = {}                        # clave de tramo -> número (comparar números es rápido)
    claves = [[ids.setdefault(t.clave, len(ids)) for t in voz.tramos] for voz in voces]

    # Secuencias que pueden ser patrón, sin contar lo ya usado: terminan en barra, no
    # cambian de dinámica después del primer tramo y tienen notas.
    candidatas = []                 # (largo, voz, índice, clave, tokens)
    for v, voz in enumerate(voces):
        for i in range(len(voz.tramos)):
            for largo in range(1, MAX_COMPASES_PATRON + 1):
                tramos_ = voz.tramos[i:i + largo]
                if len(tramos_) < largo or not tramos_[-1].barra or \
                        tramos_[-1].dinamica != tramos_[0].dinamica or tramos_[-1].gradual:
                    break           # más largo tampoco sirve
                if sum(t.notas for t in tramos_) >= MIN_NOTAS_PATRON:
                    candidatas.append((largo, v, i, tuple(claves[v][i:i + largo]),
                                       sum(len(t.tokens) for t in tramos_)))

    usados, elegidos = set(), []
    while True:
        lugares = defaultdict(list)
        for largo, v, i, clave, tokens in candidatas:
            if all((v, i + j) not in usados for j in range(largo)):
                lugares[(largo, clave, tokens)].append((v, i))
        mejor = None
        for (largo, clave, tokens), sitios in lugares.items():
            sin_solapar, ocupado = [], set()
            for v, i in sitios:
                if all((v, i + j) not in ocupado for j in range(largo)):
                    sin_solapar.append((v, i))
                    ocupado.update((v, i + j) for j in range(largo))
            k = len(sin_solapar)
            ahorro = tokens * k - (tokens + k)
            if k >= 2 and ahorro >= MIN_AHORRO_PATRON and \
                    (mejor is None or (ahorro, largo) > (mejor[0], mejor[1])):
                mejor = (ahorro, largo, clave, sin_solapar)
        if mejor is None:
            return [(clave, largo, sitios) for _, largo, clave, sitios in elegidos]
        _, largo, _, sitios = mejor
        for v, i in sitios:
            usados.update((v, i + j) for j in range(largo))
        elegidos.append(mejor)


def _planear_usos(voces, elegidos, nombres_usados):
    """Decide cómo se escribe cada secuencia repetida: si todas sus apariciones van
    seguidas en una voz, `repetir n { ... }` en el lugar; si no, un patrón con nombre
    (y `repetir n { patrón }` donde se usa varias veces seguidas)."""
    for voz in voces:
        voz.usos = {}
    patrones = {}                   # clave -> nombre
    for clave, largo, lugares in elegidos:
        grupos = []                 # apariciones seguidas: [voz, índice, veces]
        for v, i in sorted(lugares):
            # Seguidas y con la misma dinámica: entre vueltas de `repetir` no se puede
            # cambiar la dinámica.
            if grupos and grupos[-1][0] == v and grupos[-1][1] + grupos[-1][2] * largo == i \
                    and voces[v].tramos[i].dinamica == voces[v].tramos[grupos[-1][1]].dinamica:
                grupos[-1][2] += 1
            else:
                grupos.append([v, i, 1])
        en_linea = len(grupos) == 1
        for v, i, veces in grupos:
            voces[v].usos[i] = (clave, largo, veces, en_linea)
        if not en_linea:
            patrones[clave] = None
    # Nombres en el orden en que aparecen en el código.
    orden = []
    for voz in voces:
        for i in sorted(voz.usos):
            clave, largo, _, en_linea = voz.usos[i]
            if not en_linea and patrones[clave] is None:
                patrones[clave] = nombre_sin_repetir(f"motivo_{len(orden) + 1}", nombres_usados)
                orden.append((clave, largo, voz.tramos[i:i + largo]))
    return patrones, orden


# ───────────────────────── Escritura ─────────────────────────

def _texto_cadena(texto):
    return " ".join(str(texto).replace('"', "'").split())


def _escribir_tramos(tramos_, figura, sangria):
    lineas = []
    for tramo in tramos_:
        texto, figura = escribir_tokens(tramo.tokens, figura)
        if tramo.barra:
            texto = f"{texto} |" if texto else "|"
        lineas.append(sangria + texto)
    return lineas, figura


def _silencios_seguidos(voz, i):
    """Cuántos tramos iguales de solo silencio (compases enteros, en la práctica)
    empiezan en i, sin entrar en un patrón, un `repetir` o un crescendo."""
    tramo = voz.tramos[i]
    if tramo.notas or not tramo.barra:
        return 0
    n = 1
    while i + n < len(voz.tramos):
        siguiente = voz.tramos[i + n]
        if siguiente.clave != tramo.clave or siguiente.dinamica != tramo.dinamica or \
                i + n in voz.usos or i + n in voz.graduales:
            break
        n += 1
    return n


def _escribir_voz(voz, patrones, agrupar_silencios=False):
    lineas = [f"pista {voz.nombre} ({voz.instrumento}) {{"]
    figura, dinamica = NEGRA, DINAMICA_POR_DEFECTO
    i = 0
    while i < len(voz.tramos):
        tramo = voz.tramos[i]
        if i in voz.graduales:
            largo, d0, d1 = voz.graduales[i]
            if d0 != dinamica:
                lineas.append(f"  dinámica {d0}")
            tipo = "crescendo" if DINAMICAS[d1] > DINAMICAS[d0] else "diminuendo"
            cuerpo, figura = _escribir_tramos(voz.tramos[i:i + largo], figura, "    ")
            lineas += [f"  {tipo} {d1} {{"] + cuerpo + ["  }"]
            dinamica = d1
            i += largo
            continue
        if tramo.dinamica != dinamica:
            lineas.append(f"  dinámica {tramo.dinamica}")
            dinamica = tramo.dinamica
        if i in voz.usos:
            clave, largo, veces, en_linea = voz.usos[i]
            if en_linea:
                cuerpo, figura = _escribir_tramos(voz.tramos[i:i + largo], figura, "    ")
                if largo == 1:
                    lineas.append(f"  repetir {veces} {{ {cuerpo[0].strip()} }}")
                else:
                    lineas += [f"  repetir {veces} {{"] + cuerpo + ["  }"]
            else:
                nombre = patrones[clave]
                lineas.append(f"  repetir {veces} {{ {nombre} }}" if veces > 1 else f"  {nombre}")
            i += largo * veces
            continue
        veces = _silencios_seguidos(voz, i) if agrupar_silencios else 0
        if veces >= 2:
            # Con la figura escrita, aunque sea la heredada: `repetir 8 { silencio | }`
            # no dice cuánto dura cada vuelta.
            cuerpo, figura = _escribir_tramos([tramo], None, "")
            lineas.append(f"  repetir {veces} {{ {cuerpo[0]} }}")
            i += veces
            continue
        nuevas, figura = _escribir_tramos([tramo], figura, "  ")
        lineas += nuevas
        i += 1
    lineas.append("}")
    return lineas


def generar(pieza, detectar_patrones=False, intensidad="legible"):
    """Pieza -> código Compás (str).

    intensidad: 'legible' (dinámicas y acentos; las velocidades quedan aproximadas) o
    'exacta' (además '@n' donde haga falta: el código reproduce cada velocidad).
    detectar_patrones: convierte tramos repetidos en patrones y `repetir`.
    """
    if intensidad not in ("legible", "exacta"):
        raise ValueError(f"intensidad desconocida: {intensidad!r}")
    config = pieza.config
    tonica, modo = config.tonalidad
    nombrar = nombrador(tonica, modo)
    por_pista, duraciones, compas, avisos = _preparar(pieza)

    # Voces, con nombres válidos y sin repetir.
    nombres_usados = set()
    voces = []
    for pista, notas, duracion in zip(pieza.pistas, por_pista, duraciones):
        instrumento = normalizar(pista.instrumento or "")
        if instrumento not in INSTRUMENTOS:
            instrumento = INSTRUMENTO_POR_DEFECTO
        base = nombre_valido(pista.nombre, instrumento)
        separadas = separar_voces(notas) or [[]]
        if len(separadas) > 1:
            avisos.append(f"la pista '{pista.nombre}' tiene notas que se superponen y se "
                          f"escribe como {len(separadas)} pistas")
        for k, eventos in enumerate(separadas):
            nombre = nombre_sin_repetir(base if k == 0 else f"{base}_voz{k + 1}", nombres_usados)
            dinamica = DINAMICA_POR_DEFECTO
            grupos = tramos(linea_de_tiempo(eventos, duracion, compas), compas)
            tramos_, graduales = [], {}

            def agregar(grupo, bases, gradual=False):
                tokens = tuple(_token(e, b, intensidad, nombrar) for e, b in zip(grupo, bases))
                tramos_.append(_Tramo(tokens, dinamica, grupo[-1].fin % compas == 0,
                                      sum(1 for e in grupo if e.notas), gradual))

            g = 0
            while g < len(grupos):
                hallado = _gradual(grupos[g:], dinamica, intensidad)
                if hallado:
                    # Si uno que empieza más adelante, dentro de este, ahorra más, se
                    # espera a ese (el de aquí se comería su principio).
                    largo, d0, d1, ahorro = hallado
                    for h in range(g + 1, g + largo):
                        otro = _gradual(grupos[h:], d0, intensidad)
                        if otro and otro[3] > ahorro:
                            hallado = None
                            break
                if hallado:
                    graduales[g] = (largo, d0, d1)
                    dinamica = d1
                    sub = grupos[g:g + largo]
                    for grupo, bases in zip(sub, _bases_graduales(sub, DINAMICAS[d0],
                                                                  DINAMICAS[d1])):
                        agregar(grupo, bases, gradual=True)
                    g += largo
                    continue
                velocidades = [n.velocidad for e in grupos[g] for n in e.notas]
                dinamica = elegir_dinamica(velocidades, dinamica, intensidad)
                agregar(grupos[g], [DINAMICAS[dinamica]] * len(grupos[g]))
                g += 1
            voces.append(_Voz(nombre, instrumento, tramos_, graduales=graduales))

    elegidos = _buscar_patrones(voces) if detectar_patrones else []
    patrones, orden = _planear_usos(voces, elegidos, nombres_usados)

    lineas = [f"// {aviso}" for aviso in avisos]
    if avisos:
        lineas.append("")
    if config.titulo:
        lineas.append(f'título "{_texto_cadena(config.titulo)}"')
    if config.autor:
        lineas.append(f'autor "{_texto_cadena(config.autor)}"')
    lineas += [f"tempo {config.tempo}",
               f"compás {config.compas[0]}/{config.compas[1]}",
               f"tonalidad {tonica} {modo}"]
    for clave, largo, tramos_ in orden:
        cuerpo, _ = _escribir_tramos(tramos_, NEGRA, "  ")
        lineas += ["", f"patrón {patrones[clave]} {{"] + cuerpo + ["}"]
    for voz in voces:
        lineas += [""] + _escribir_voz(voz, patrones, agrupar_silencios=detectar_patrones)
    return "\n".join(lineas) + "\n"
