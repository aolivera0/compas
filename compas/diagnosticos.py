"""Errores, advertencias y avisos que produce cualquier etapa del procesador.

Todas las etapas (sintaxis, análisis semántico, importador MIDI) reportan con
esta misma clase, así la CLI y el editor web los muestran igual.
"""
from dataclasses import dataclass, asdict

ERROR = "error"
ADVERTENCIA = "advertencia"
INFO = "info"


@dataclass
class Diagnostico:
    tipo: str               # ERROR, ADVERTENCIA o INFO
    mensaje: str
    linea: int | None = None
    columna: int | None = None      # contada desde 1
    longitud: int = 1               # caracteres a subrayar en el editor
    compas: int | None = None       # número de compás afectado, si aplica

    def __str__(self):
        donde = f"línea {self.linea}" if self.linea else "programa"
        if self.columna:
            donde += f", columna {self.columna}"
        return f"[{self.tipo}] {donde}: {self.mensaje}"

    def a_json(self):
        return {k: v for k, v in asdict(self).items() if v is not None}


def hay_errores(diagnosticos):
    return any(d.tipo == ERROR for d in diagnosticos)
