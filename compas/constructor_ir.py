"""Visitor de ANTLR que recorre el árbol sintáctico y construye la IR.

PENDIENTE. Responsabilidades:
- Configuración global (título, tempo, compás, tonalidad) -> Configuracion.
- Tabla de patrones; expandir usos de patrón y `repetir`.
- Estado por pista: tiempo actual, duración heredada, dinámica actual,
  crescendo/diminuendo (interpolar la velocidad por el inicio de cada nota).
- Velocidad: @n manda; si no, dinámica (o interpolación) + acento (teoria.ACENTOS).
- Ligaduras y puntillos -> duración en ticks (teoria.duracion_figura).
- Transformaciones (ver transformaciones.py) sobre fragmentos ya expandidos.
- Guardar el Origen (línea, columna, patrón) de cada nota y cada barra.
- Errores semánticos que impiden construir: patrón no definido, recursión entre
  patrones, nota fuera del rango MIDI.

Un patrón hereda la dinámica del lugar donde se usa, no del lugar donde se define.
"""
from .generado.CompasVisitor import CompasVisitor


class ConstructorIR(CompasVisitor):
    def __init__(self):
        self.diagnosticos = []


def construir(arbol):
    """Árbol de ANTLR -> (Pieza, diagnosticos)."""
    raise NotImplementedError("constructor de la IR")
