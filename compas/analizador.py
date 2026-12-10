"""Análisis semántico de una pieza ya construida (docs/semantica.md).

Revisa lo que solo se puede saber con la pieza completa:
- compases: cada tramo entre dos barras debe durar exactamente un compás;
- registro: notas que el instrumento de la pista no alcanza;
- pistas de duración distinta;
- notas fuera de la tonalidad.

Los chequeos por nota se reportan una vez por lugar del código (una nota escrita en
un patrón que se usa diez veces da un solo mensaje), con un máximo por pista.
"""
from fractions import Fraction

from .diagnosticos import ADVERTENCIA, ERROR, INFO, Diagnostico
from .teoria import INSTRUMENTOS, nombre_nota, notas_de_la_escala, usa_bemoles

MAX_POR_PISTA = 5                 # mensajes por nota antes de resumir
UMBRAL_TONALIDAD = Fraction(1, 4)  # más de 1/4 de notas fuera: ¿falta declarar la tonalidad?


def _tiempos(ticks, config):
    """Ticks -> número de tiempos del compás, en texto: 4, 1, 2,5."""
    pulso = Fraction(config.ppq * 4, config.compas[1])
    valor = Fraction(ticks) / pulso
    texto = str(valor.numerator) if valor.denominator == 1 else f"{float(valor):.2f}".rstrip("0").replace(".", ",")
    return f"{texto} tiempo" if valor == 1 else f"{texto} tiempos"


def _compases(ticks, config):
    valor = Fraction(ticks, config.ticks_por_compas)
    texto = str(valor.numerator) if valor.denominator == 1 else f"{float(valor):.2f}".rstrip("0").replace(".", ",")
    return f"{texto} compás" if valor == 1 else f"{texto} compases"


def _en(origen):
    return f" (en el patrón '{origen.patron}')" if origen and origen.patron else ""


def _diag(tipo, mensaje, origen=None, compas=None):
    if origen is None:
        return Diagnostico(tipo, mensaje, compas=compas)
    return Diagnostico(tipo, mensaje, origen.linea, origen.columna, origen.longitud, compas)


class _PorLugar:
    """Junta diagnósticos por nota: uno por lugar del código y a lo sumo MAX_POR_PISTA."""

    def __init__(self):
        self.vistos = set()
        self.lista = []
        self.omitidos = 0

    def agregar(self, origen, crear):
        clave = (origen.linea, origen.columna) if origen else None
        if clave is not None and clave in self.vistos:
            return
        self.vistos.add(clave)
        if len(self.lista) < MAX_POR_PISTA:
            self.lista.append(crear())
        else:
            self.omitidos += 1


def _revisar_compases(pista, config):
    """Cada tramo entre barras debe durar uno o varios compases completos. Sin barras,
    la pista entera es un tramo y solo se revisa que el último compás esté completo."""
    diagnosticos = []
    nombre_compas = f"{config.compas[0]}/{config.compas[1]}"
    completo = config.ticks_por_compas
    reportadas = set()
    anterior, numero = 0, 0
    for barra in sorted(pista.barras, key=lambda b: b.tiempo):
        largo = barra.tiempo - anterior
        if largo == 0:        # barra duplicada (p. ej. al final de un patrón y después de usarlo)
            continue
        if largo % completo == 0:   # uno o varios compases completos: las barras son opcionales
            numero += largo // completo
            anterior = barra.tiempo
            continue
        numero += 1
        clave = (barra.origen.linea, barra.origen.columna) if barra.origen else numero
        if clave not in reportadas:
            reportadas.add(clave)
            diagnosticos.append(_diag(
                ERROR,
                f"el compás {numero} de '{pista.nombre}' suma {_tiempos(largo, config)}; "
                f"un compás de {nombre_compas} tiene {_tiempos(completo, config)}{_en(barra.origen)}",
                barra.origen, numero))
        anterior = barra.tiempo

    resto = (pista.duracion - anterior) % completo
    if resto:
        numero += (pista.duracion - anterior) // completo
        diagnosticos.append(_diag(
            ADVERTENCIA,
            f"el último compás de '{pista.nombre}' está incompleto: suma {_tiempos(resto, config)} "
            f"de {_tiempos(completo, config)}", compas=numero + 1))
    return diagnosticos


def _revisar_registro(pista, bemoles):
    _, grave, agudo = INSTRUMENTOS[pista.instrumento]
    rango = f"{nombre_nota(grave, bemoles)} a {nombre_nota(agudo, bemoles)}"
    juntos = _PorLugar()
    for n in pista.notas:
        if grave <= n.altura <= agudo:
            continue
        lado = "por debajo" if n.altura < grave else "por encima"
        juntos.agregar(n.origen, lambda n=n, lado=lado: _diag(
            ADVERTENCIA,
            f"{pista.instrumento}: {nombre_nota(n.altura, bemoles)} está {lado} de su registro "
            f"({rango}){_en(n.origen)}", n.origen))
    diagnosticos = juntos.lista
    if juntos.omitidos:
        diagnosticos.append(_diag(ADVERTENCIA, f"{pista.instrumento} ('{pista.nombre}'): "
                                               f"{juntos.omitidos} nota(s) más fuera de su registro"))
    return diagnosticos


def _revisar_tonalidad(pieza, bemoles):
    tonica, modo = pieza.config.tonalidad
    escala = notas_de_la_escala(tonica, modo)
    todas = [n for p in pieza.pistas for n in p.notas]
    # Las notas transpuestas o invertidas se omiten: cambiar de tonalidad suele ser a propósito.
    todas = [n for n in todas if not (n.origen and n.origen.transformada)]
    if not todas:
        return []
    fuera = [(p, n) for p in pieza.pistas for n in p.notas
             if n.altura % 12 not in escala and not (n.origen and n.origen.transformada)]
    if not fuera:
        return []
    if Fraction(len(fuera), len(todas)) > UMBRAL_TONALIDAD:
        return [_diag(INFO, f"{len(fuera)} de {len(todas)} notas no pertenecen a {tonica} {modo}; "
                            "¿falta declarar la tonalidad?")]
    diagnosticos = []
    for pista in pieza.pistas:
        juntos = _PorLugar()
        for p, n in fuera:
            if p is pista:
                juntos.agregar(n.origen, lambda n=n: _diag(
                    INFO, f"{nombre_nota(n.altura, bemoles)} no pertenece a {tonica} {modo}"
                          f"{_en(n.origen)}", n.origen))
        diagnosticos += juntos.lista
        if juntos.omitidos:
            diagnosticos.append(_diag(INFO, f"'{pista.nombre}': {juntos.omitidos} nota(s) más "
                                            f"fuera de {tonica} {modo}"))
    return diagnosticos


def _revisar_duraciones(pieza):
    if len(pieza.pistas) < 2:
        return []
    larga = max(pieza.pistas, key=lambda p: p.duracion)
    return [_diag(ADVERTENCIA,
                  f"la pista '{p.nombre}' dura {_compases(p.duracion, pieza.config)} y "
                  f"'{larga.nombre}' dura {_compases(larga.duracion, pieza.config)}")
            for p in pieza.pistas if p.duracion != larga.duracion]


def analizar(pieza):
    """Pieza -> lista de Diagnostico."""
    tonica, modo = pieza.config.tonalidad
    bemoles = usa_bemoles(tonica, modo)
    diagnosticos = []
    for pista in pieza.pistas:
        diagnosticos += _revisar_compases(pista, pieza.config)
        diagnosticos += _revisar_registro(pista, bemoles)
    diagnosticos += _revisar_duraciones(pieza)
    diagnosticos += _revisar_tonalidad(pieza, bemoles)
    return diagnosticos
