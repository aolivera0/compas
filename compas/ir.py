"""Representación intermedia (IR): la pieza como eventos con tiempo absoluto.

Es el punto de encuentro de todo el sistema:

    código Compás --(ANTLR + ConstructorIR)--> IR --> MIDI / generador de código / piano roll
    archivo MIDI  --(importador)-------------> IR
    piano roll    --(JSON)-------------------> IR

El formato JSON (a_json / desde_json) está documentado en docs/formato_json.md.
"""
from dataclasses import dataclass, field

from .teoria import DINAMICA_POR_DEFECTO, DINAMICAS, INSTRUMENTO_POR_DEFECTO, PPQ


@dataclass
class Origen:
    """Dónde está escrita una nota en el código (para resaltarla y editarla)."""
    linea: int
    columna: int                 # desde 1
    longitud: int = 1
    patron: str | None = None    # patrón del que viene la nota, si viene de uno
    transformada: bool = False   # pasó por transponer o invertir: su altura no es la escrita
    # Lo que la hizo sonar donde suena, de afuera hacia adentro: usos de patrón,
    # transformaciones, `repetir` y crescendos, como (línea, columna, línea final,
    # columna final) del texto; el final no se incluye. Sirve para que el editor
    # encuentre las notas que salen de un `transponer(...)` o de un patrón usado ahí.
    usos: tuple = ()

    def __post_init__(self):
        self.usos = tuple(tuple(u) for u in self.usos)

    def a_json(self):
        d = {"linea": self.linea, "columna": self.columna, "longitud": self.longitud}
        if self.patron:
            d["patron"] = self.patron
        if self.transformada:
            d["transformada"] = True
        if self.usos:
            d["usos"] = [list(u) for u in self.usos]
        return d


@dataclass
class Nota:
    inicio: int          # ticks desde el comienzo de la pieza
    duracion: int        # ticks
    altura: int          # número MIDI: do4 = 60
    velocidad: int = DINAMICAS[DINAMICA_POR_DEFECTO]   # 1..127
    origen: Origen | None = None

    @property
    def fin(self):
        return self.inicio + self.duracion

    def a_json(self):
        d = {"inicio": self.inicio, "duracion": self.duracion,
             "altura": self.altura, "velocidad": self.velocidad}
        if self.origen:
            d["origen"] = self.origen.a_json()
        return d


@dataclass
class Barra:
    """Una barra de compás '|' escrita en el código: el analizador comprueba
    que en ese instante empiece un compás."""
    tiempo: int
    origen: Origen | None = None


@dataclass
class Pista:
    nombre: str
    instrumento: str = INSTRUMENTO_POR_DEFECTO
    notas: list[Nota] = field(default_factory=list)
    barras: list[Barra] = field(default_factory=list)
    duracion: int = 0    # ticks, incluidos los silencios finales

    def a_json(self):
        return {"nombre": self.nombre, "instrumento": self.instrumento,
                "duracion": self.duracion,
                "notas": [n.a_json() for n in self.notas]}


@dataclass
class Configuracion:
    titulo: str | None = None
    autor: str | None = None
    tempo: int = 100                     # negras por minuto
    compas: tuple[int, int] = (4, 4)
    tonalidad: tuple[str, str] = ("do", "mayor")
    ppq: int = PPQ

    @property
    def ticks_por_compas(self):
        numerador, denominador = self.compas
        return numerador * self.ppq * 4 // denominador

    def a_json(self):
        d = {"tempo": self.tempo, "compas": list(self.compas),
             "tonalidad": " ".join(self.tonalidad), "ppq": self.ppq}
        if self.titulo:
            d["titulo"] = self.titulo
        if self.autor:
            d["autor"] = self.autor
        return d


@dataclass
class Pieza:
    config: Configuracion = field(default_factory=Configuracion)
    pistas: list[Pista] = field(default_factory=list)

    @property
    def duracion(self):
        return max((p.duracion for p in self.pistas), default=0)

    def a_json(self):
        return {"config": self.config.a_json(),
                "pistas": [p.a_json() for p in self.pistas]}

    @classmethod
    def desde_json(cls, datos):
        c = datos.get("config", {})
        tonica, modo = c.get("tonalidad", "do mayor").split()
        config = Configuracion(
            titulo=c.get("titulo"), autor=c.get("autor"),
            tempo=c.get("tempo", 100), compas=tuple(c.get("compas", (4, 4))),
            tonalidad=(tonica, modo), ppq=c.get("ppq", PPQ))
        pistas = []
        for p in datos.get("pistas", []):
            notas = [Nota(n["inicio"], n["duracion"], n["altura"],
                          n.get("velocidad", DINAMICAS[DINAMICA_POR_DEFECTO]),
                          Origen(**n["origen"]) if n.get("origen") else None)
                     for n in p.get("notas", [])]
            notas.sort(key=lambda n: (n.inicio, n.altura))
            duracion = max([p.get("duracion", 0)] + [n.fin for n in notas])
            pistas.append(Pista(p["nombre"], p.get("instrumento", INSTRUMENTO_POR_DEFECTO),
                                notas, duracion=duracion))
        return cls(config, pistas)
