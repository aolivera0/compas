"""Visitor de ANTLR que recorre el árbol sintáctico y construye la IR.

Implementa las reglas de docs/semantica.md:
- La configuración es global aunque se escriba entre pistas: se lee primero.
- Los patrones se recogen antes de construir las pistas, así se pueden usar antes
  de definirlos. Usar un patrón lo expande en el tiempo actual.
- Mientras se expande una pista se lleva:
    destino   el fragmento al que se agregan notas, barras y tiempo;
    figura    la duración heredada del cuerpo (pista o patrón) que se está leyendo;
    dinamica  la velocidad base vigente en la pista;
    pila      los patrones en expansión (para el origen de las notas y la recursión).
- Las velocidades se resuelven al final: @n manda; si no, base + acento.
  Un crescendo ajusta la base de las notas de su bloque.
"""
import difflib
import math
from dataclasses import dataclass, replace

from . import transformaciones as tr
from .diagnosticos import ADVERTENCIA, ERROR, INFO, Diagnostico
from .generado.CompasVisitor import CompasVisitor
from .ir import Barra, Configuracion, Nota, Origen, Pieza, Pista
from .sintaxis import parsear
from .teoria import (ACENTOS, DINAMICA_POR_DEFECTO, DINAMICAS, FIGURA_POR_DEFECTO,
                     INSTRUMENTO_POR_DEFECTO, INSTRUMENTOS, altura_midi, duracion_figura,
                     limitar_velocidad, normalizar)
from .transformaciones import Fragmento

DENOMINADORES_USUALES = {1, 2, 4, 8, 16}


@dataclass
class _Nota:
    """Nota en construcción: guarda cómo se calcula su velocidad."""
    inicio: int
    duracion: int
    altura: int
    origen: Origen
    base: int                    # velocidad de la dinámica vigente (o del crescendo)
    acento: int = 0
    explicita: int | None = None # @n propio o del acorde
    fija: bool = False           # un crescendo interno ya ajustó su base

    @property
    def velocidad(self):
        if self.explicita is not None:
            return limitar_velocidad(self.explicita)
        return limitar_velocidad(self.base + self.acento)


def _posicion(nodo):
    """(línea, columna desde 1, longitud) de un contexto, token o nodo terminal."""
    if hasattr(nodo, "getSymbol"):
        nodo = nodo.getSymbol()
    if hasattr(nodo, "stop") and hasattr(nodo, "start") and not isinstance(nodo.start, int):
        ini, fin = nodo.start, nodo.stop
        if fin is not None and fin.line == ini.line:
            longitud = fin.stop - ini.start + 1
        else:
            longitud = len(ini.text or " ")
        return ini.line, ini.column + 1, max(1, longitud)
    return nodo.line, nodo.column + 1, max(1, len(nodo.text or " "))


def _redondear(x):
    return math.floor(x + 0.5)


class ConstructorIR(CompasVisitor):
    def __init__(self):
        self.diagnosticos = []
        self.config = Configuracion()
        self.config_vista = {}         # clave -> línea donde se definió
        self.patrones = {}             # nombre -> PatronContext
        self.usados = set()
        self.ciclos_reportados = set()
        # Estado durante la expansión de una pista
        self.destino = None
        self.figura = duracion_figura(FIGURA_POR_DEFECTO)
        self.dinamica = DINAMICAS[DINAMICA_POR_DEFECTO]
        self.pila = []
        self.usos = []                 # rangos de usos y transformaciones que se están expandiendo

    def _diag(self, tipo, mensaje, nodo=None):
        linea = columna = None
        longitud = 1
        if nodo is not None:
            linea, columna, longitud = _posicion(nodo)
        self.diagnosticos.append(Diagnostico(tipo, mensaje, linea, columna, longitud))

    # ───────────────────────── Programa ─────────────────────────

    def visitPrograma(self, ctx):
        pistas_ctx = []
        for decl in ctx.declaracion():
            if decl.configuracion():
                self.visit(decl.configuracion())
            elif decl.patron():
                self._registrar_patron(decl.patron())
            else:
                pistas_ctx.append(decl.pista())

        if not pistas_ctx:
            self._diag(ERROR, "el programa no tiene ninguna pista")

        pistas, lineas = [], {}
        for pctx in pistas_ctx:
            pista = self._construir_pista(pctx)
            if pista.nombre in lineas:
                self._diag(ERROR, f"ya existe una pista llamada '{pista.nombre}' "
                                  f"(línea {lineas[pista.nombre]})", pctx.ID(0))
                continue
            lineas[pista.nombre] = pctx.start.line
            pistas.append(pista)

        for nombre, pctx in self.patrones.items():
            if nombre not in self.usados:
                self._diag(INFO, f"el patrón '{nombre}' se define pero no se usa", pctx.ID())
        return Pieza(self.config, pistas)

    # ───────────────────────── Configuración ─────────────────────────

    def _config_repetida(self, clave, ctx):
        if clave in self.config_vista:
            self._diag(ADVERTENCIA, f"'{clave}' ya se definió en la línea "
                                    f"{self.config_vista[clave]}; vale la última", ctx)
        self.config_vista[clave] = ctx.start.line

    def visitTitulo(self, ctx):
        self._config_repetida("título", ctx)
        self.config.titulo = ctx.CADENA().getText()[1:-1]

    def visitAutor(self, ctx):
        self._config_repetida("autor", ctx)
        self.config.autor = ctx.CADENA().getText()[1:-1]

    def visitTempo(self, ctx):
        self._config_repetida("tempo", ctx)
        tempo = int(ctx.NUM().getText())
        if tempo <= 0:
            self._diag(ERROR, "el tempo debe ser mayor que 0", ctx)
            return
        self.config.tempo = tempo

    def visitMetrica(self, ctx):
        self._config_repetida("compás", ctx)
        num, den = int(ctx.NUM(0).getText()), int(ctx.NUM(1).getText())
        if num <= 0 or den <= 0:
            self._diag(ERROR, "los números del compás deben ser mayores que 0", ctx)
            return
        if den not in DENOMINADORES_USUALES:
            self._diag(ADVERTENCIA, f"compás {num}/{den}: el denominador suele ser "
                                    "1, 2, 4, 8 o 16", ctx)
        self.config.compas = (num, den)

    def visitTonalidad(self, ctx):
        self._config_repetida("tonalidad", ctx)
        self.config.tonalidad = (ctx.TONICA().getText(), ctx.modo().getText())

    # ───────────────────────── Patrones y pistas ─────────────────────────

    def _registrar_patron(self, ctx):
        nombre = ctx.ID().getText()
        if nombre in self.patrones:
            linea = self.patrones[nombre].start.line
            self._diag(ERROR, f"el patrón '{nombre}' ya se definió en la línea {linea}", ctx.ID())
            return
        self.patrones[nombre] = ctx

    def _construir_pista(self, ctx):
        nombre = ctx.ID(0).getText()
        instrumento = INSTRUMENTO_POR_DEFECTO
        if ctx.instrumento is not None:
            pedido = normalizar(ctx.instrumento.text)
            if pedido in INSTRUMENTOS:
                instrumento = pedido
            else:
                self._diag(INFO, f"instrumento desconocido '{ctx.instrumento.text}'; se usa "
                                 f"{INSTRUMENTO_POR_DEFECTO}. Disponibles: "
                                 f"{', '.join(INSTRUMENTOS)}", ctx.instrumento)

        self.figura = duracion_figura(FIGURA_POR_DEFECTO)
        self.dinamica = DINAMICAS[DINAMICA_POR_DEFECTO]
        self.pila = []
        self.usos = []                 # rangos de usos y transformaciones que se están expandiendo
        frag = self._expandir_en_nuevo(ctx.bloque().elemento())

        notas = [Nota(n.inicio, n.duracion, n.altura, n.velocidad, n.origen) for n in frag.notas]
        notas.sort(key=lambda n: (n.inicio, n.altura))
        barras = sorted(frag.barras, key=lambda b: b.tiempo)
        return Pista(nombre, instrumento, notas, barras, frag.duracion)

    def _expandir_en_nuevo(self, elementos):
        """Expande los elementos en un fragmento nuevo (tiempos desde 0) y lo devuelve."""
        anterior, self.destino = self.destino, Fragmento()
        try:
            for e in elementos:
                self.visit(e)
            return self.destino
        finally:
            self.destino = anterior

    def _expandir_patron(self, nombre, nodo):
        """Expande el patrón al final de self.destino."""
        if nombre not in self.patrones:
            sugerencia = difflib.get_close_matches(nombre, self.patrones, n=1)
            extra = f"; ¿quisiste decir '{sugerencia[0]}'?" if sugerencia else ""
            self._diag(ERROR, f"el patrón '{nombre}' no está definido{extra}", nodo)
            return
        if nombre in self.pila:
            ciclo = self.pila[self.pila.index(nombre):] + [nombre]
            clave = frozenset(ciclo)
            if clave not in self.ciclos_reportados:
                self.ciclos_reportados.add(clave)
                self._diag(ERROR, f"recursión entre patrones: {' → '.join(ciclo)}", nodo)
            return

        self.usados.add(nombre)
        figura_del_llamador = self.figura
        self.figura = duracion_figura(FIGURA_POR_DEFECTO)
        self.pila.append(nombre)
        try:
            for e in self.patrones[nombre].bloque().elemento():
                self.visit(e)
        finally:
            self.pila.pop()
            self.figura = figura_del_llamador

    # ───────────────────────── Ayudas para notas ─────────────────────────

    def _valor(self, ctx):
        return duracion_figura(ctx.figura().getText(), ctx.puntillo is not None)

    def _duracion(self, duracion_ctx, ligaduras):
        """Duración en ticks; actualiza la figura heredada si la nota escribe la suya."""
        if duracion_ctx is not None:
            self.figura = self._valor(duracion_ctx.valor())
        return self.figura + sum(self._valor(lig.valor()) for lig in ligaduras)

    def _origen(self, terminal):
        tok = terminal.getSymbol()
        return Origen(tok.line, tok.column + 1, len(tok.text), self.pila[-1] if self.pila else None,
                      usos=tuple(self.usos))

    @staticmethod
    def _rango(nodo):
        """(línea, columna, línea final, columna final) del texto de un nodo; columnas
        desde 1 y el final sin incluir."""
        if hasattr(nodo, "getSymbol"):
            tok = nodo.getSymbol()
            return (tok.line, tok.column + 1, tok.line, tok.column + 1 + len(tok.text))
        ini, fin = nodo.start, nodo.stop or nodo.start
        return (ini.line, ini.column + 1, fin.line, fin.column + 1 + len(fin.text or " "))

    def _usando(self, nodo, hacer):
        """Hace `hacer()` con el texto de `nodo` en la pila de usos."""
        self.usos.append(self._rango(nodo))
        try:
            return hacer()
        finally:
            self.usos.pop()

    def _altura(self, terminal):
        texto = terminal.getText()
        altura = altura_midi(texto)
        if not 0 <= altura <= 127:
            self._diag(ERROR, f"la nota {texto} es más aguda que sol9, la nota más aguda de MIDI",
                       terminal)
            return None
        return altura

    def _intensidad(self, ctx):
        if ctx is None:
            return None
        valor = int(ctx.NUM().getText())
        if not 1 <= valor <= 127:
            extra = " (@0 equivale a soltar la nota en MIDI)" if valor == 0 else ""
            self._diag(ERROR, f"la intensidad @{valor} está fuera del rango 1 a 127{extra}", ctx)
        return valor

    def _emitir(self, altura, duracion, origen, articulacion, explicita):
        acento = ACENTOS[articulacion.getText()] if articulacion is not None else 0
        self.destino.notas.append(
            _Nota(self.destino.duracion, duracion, altura, origen, self.dinamica, acento, explicita))

    # ───────────────────────── Elementos ─────────────────────────

    def visitElemNota(self, ctx):
        n = ctx.nota()
        duracion = self._duracion(n.duracion(), n.ligadura())
        altura = self._altura(n.ALTURA())
        if altura is not None:
            self._emitir(altura, duracion, self._origen(n.ALTURA()), n.articulacion(),
                         self._intensidad(n.intensidad()))
        self.destino.duracion += duracion

    def visitElemAcorde(self, ctx):
        a = ctx.acorde()
        duracion = self._duracion(a.duracion(), a.ligadura())
        general = self._intensidad(a.intensidad())
        vistas = set()
        for na in a.notaAcorde():
            altura = self._altura(na.ALTURA())
            if altura is None:
                continue
            if altura in vistas:
                self._diag(ADVERTENCIA, f"la nota {na.ALTURA().getText()} está repetida en el acorde",
                           na.ALTURA())
                continue
            vistas.add(altura)
            propia = self._intensidad(na.intensidad())
            self._emitir(altura, duracion, self._origen(na.ALTURA()), a.articulacion(),
                         propia if propia is not None else general)
        self.destino.duracion += duracion

    def visitElemSilencio(self, ctx):
        s = ctx.silencio()
        self.destino.duracion += self._duracion(s.duracion(), s.ligadura())

    def visitBarra(self, ctx):
        tok = ctx.start
        origen = Origen(tok.line, tok.column + 1, 1, self.pila[-1] if self.pila else None)
        self.destino.barras.append(Barra(self.destino.duracion, origen))

    def visitRepetir(self, ctx):
        veces = int(ctx.NUM().getText())
        if veces < 1:
            self._diag(ERROR, "repetir necesita al menos 1 repetición", ctx)
            return
        # La duración heredada sigue el texto: cada vuelta empieza con la figura
        # que había antes del bloque.
        figura_inicial = self.figura
        def vueltas():
            for _ in range(veces):
                self.figura = figura_inicial
                for e in ctx.bloque().elemento():
                    self.visit(e)
        self._usando(ctx, vueltas)

    def visitDinamica(self, ctx):
        self.dinamica = DINAMICAS[ctx.nivel().getText()]

    def visitGradual(self, ctx):
        tipo, nivel = ctx.tipo.text, ctx.nivel().getText()
        v0, v1 = self.dinamica, DINAMICAS[nivel]
        if v1 == v0:
            self._diag(ADVERTENCIA, f"este {tipo} va hacia la dinámica actual ({nivel}) "
                                    "y no cambia la intensidad", ctx.start)
        elif tipo == "crescendo" and v1 < v0:
            self._diag(ADVERTENCIA, f"un crescendo hacia {nivel} baja la intensidad; "
                                    "¿quisiste diminuendo?", ctx.start)
        elif tipo == "diminuendo" and v1 > v0:
            self._diag(ADVERTENCIA, f"un diminuendo hacia {nivel} sube la intensidad; "
                                    "¿quisiste crescendo?", ctx.start)

        frag = self._usando(ctx, lambda: self._expandir_en_nuevo(ctx.bloque().elemento()))
        total = frag.duracion
        for n in frag.notas:
            if not n.fija:
                n.base = _redondear(v0 + (v1 - v0) * n.inicio / total) if total else v1
                n.fija = True
        self.destino.agregar(frag)
        self.dinamica = v1

    def visitUsoPatron(self, ctx):
        self._usando(ctx.ID(), lambda: self._expandir_patron(ctx.ID().getText(), ctx.ID()))

    # ───────────────────────── Transformaciones ─────────────────────────

    def visitElemTransformacion(self, ctx):
        t = ctx.transformacion()
        self.destino.agregar(self._usando(t, lambda: self.visit(t)))

    def visitMusicaPatron(self, ctx):
        anterior, self.destino = self.destino, Fragmento()
        try:
            self._usando(ctx.ID(), lambda: self._expandir_patron(ctx.ID().getText(), ctx.ID()))
            return self.destino
        finally:
            self.destino = anterior

    def visitMusicaBloque(self, ctx):
        return self._expandir_en_nuevo(ctx.bloque().elemento())

    def visitMusicaTransformada(self, ctx):
        t = ctx.transformacion()
        return self._usando(t, lambda: self.visit(t))

    @staticmethod
    def _marcar_transformadas(f):
        for n in f.notas:
            if n.origen is not None and not n.origen.transformada:
                n.origen = replace(n.origen, transformada=True)
        return f

    def _alturas_validas(self, f, ctx):
        fuera = [n for n in f.notas if not 0 <= n.altura <= 127]
        if fuera:
            self._diag(ERROR, f"la transformación deja {len(fuera)} nota(s) fuera del rango "
                              "MIDI (0 a 127); se omiten", ctx.start)
            f.notas = [n for n in f.notas if 0 <= n.altura <= 127]
        return f

    def visitTransponer(self, ctx):
        f = self.visit(ctx.musica())
        e = ctx.entero()
        semitonos = int(e.NUM().getText())
        if e.signo is not None and e.signo.text == "-":
            semitonos = -semitonos
        return self._alturas_validas(self._marcar_transformadas(tr.transponer(f, semitonos)), ctx)

    def visitRetrogradar(self, ctx):
        return tr.retrogradar(self.visit(ctx.musica()))

    def visitInvertir(self, ctx):
        return self._alturas_validas(self._marcar_transformadas(tr.invertir(self.visit(ctx.musica()))), ctx)

    def visitAumentar(self, ctx):
        return tr.aumentar(self.visit(ctx.musica()))

    def visitDisminuir(self, ctx):
        f = self.visit(ctx.musica())
        if not tr.se_puede_disminuir(f):
            self._diag(ERROR, "disminuir dejaría duraciones que no son un número entero de "
                              "ticks; se deja el fragmento sin cambiar", ctx.start)
            return f
        return tr.disminuir(f)


def construir(arbol):
    """Árbol de ANTLR -> (Pieza, diagnosticos)."""
    constructor = ConstructorIR()
    pieza = constructor.visit(arbol)
    # Un patrón usado varias veces repetiría sus mensajes: se dejan una sola vez.
    vistos, diagnosticos = set(), []
    for d in constructor.diagnosticos:
        clave = (d.tipo, d.mensaje, d.linea, d.columna)
        if clave not in vistos:
            vistos.add(clave)
            diagnosticos.append(d)
    return pieza, diagnosticos


def construir_desde_texto(texto):
    """Código Compás -> (Pieza o None si hay errores de sintaxis, diagnosticos)."""
    arbol, diagnosticos = parsear(texto)
    if any(d.tipo == ERROR for d in diagnosticos):
        return None, diagnosticos
    pieza, mas = construir(arbol)
    return pieza, diagnosticos + mas
