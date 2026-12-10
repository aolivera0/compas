"""Transformaciones musicales sobre fragmentos ya expandidos (docs/semantica.md).

Un fragmento es un trozo de música con tiempos relativos a su propio inicio:
sus notas, sus barras y su duración total (incluidos los silencios finales).
Las notas y barras pueden ser de cualquier dataclass que tenga los campos
`inicio`, `duracion` y `altura` (notas) o `tiempo` (barras); las funciones
devuelven fragmentos nuevos y no modifican el original.
"""
from dataclasses import dataclass, field, replace


@dataclass
class Fragmento:
    notas: list = field(default_factory=list)
    barras: list = field(default_factory=list)
    duracion: int = 0

    def agregar(self, otro):
        """Pega `otro` al final de este fragmento."""
        d = self.duracion
        self.notas += [replace(n, inicio=n.inicio + d) for n in otro.notas]
        self.barras += [replace(b, tiempo=b.tiempo + d) for b in otro.barras]
        self.duracion += otro.duracion


def _ordenado(notas, barras, duracion):
    return Fragmento(sorted(notas, key=lambda n: (n.inicio, n.altura)),
                     sorted(barras, key=lambda b: b.tiempo), duracion)


def transponer(f, semitonos):
    return Fragmento([replace(n, altura=n.altura + semitonos) for n in f.notas],
                     list(f.barras), f.duracion)


def retrogradar(f):
    d = f.duracion
    return _ordenado([replace(n, inicio=d - (n.inicio + n.duracion)) for n in f.notas],
                     [replace(b, tiempo=d - b.tiempo) for b in f.barras], d)


def invertir(f):
    """Refleja las alturas respecto a la nota más grave de las que empiezan primero."""
    if not f.notas:
        return Fragmento([], list(f.barras), f.duracion)
    primero = min(n.inicio for n in f.notas)
    eje = min(n.altura for n in f.notas if n.inicio == primero)
    return _ordenado([replace(n, altura=2 * eje - n.altura) for n in f.notas],
                     f.barras, f.duracion)


def _escalar(f, num, den):
    return _ordenado([replace(n, inicio=n.inicio * num // den, duracion=n.duracion * num // den)
                      for n in f.notas],
                     [replace(b, tiempo=b.tiempo * num // den) for b in f.barras],
                     f.duracion * num // den)


def aumentar(f):
    return _escalar(f, 2, 1)


def se_puede_disminuir(f):
    """Falso si dividir entre 2 dejaría algún tiempo que no es un número entero de ticks."""
    valores = [f.duracion] + [b.tiempo for b in f.barras]
    for n in f.notas:
        valores += [n.inicio, n.duracion]
    return all(v % 2 == 0 for v in valores)


def disminuir(f):
    return _escalar(f, 1, 2)
