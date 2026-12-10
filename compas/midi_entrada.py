"""Descompilación: archivo MIDI -> IR.

Pasos:
1. Leer el archivo con mido (tipo 0 o 1) y pasar cada pista a tiempos absolutos.
2. Configuración: primer tempo, primer compás y primera armadura. Si cambian a lo
   largo de la pieza, advertencia (Compás tiene un solo tempo, compás y tonalidad).
   Sin armadura, la tonalidad se deduce de las notas (Krumhansl-Schmuckler).
3. Notas: emparejar note_on con note_off (note_on con velocidad 0 también cierra).
   Una pista de Compás por cada par (pista MIDI, canal). El canal 10 (percusión) se
   ignora con una advertencia.
4. Tiempos: de la resolución del archivo a la de Compás (480) y luego a la rejilla de
   semicorchea, la figura más corta que Compás puede escribir.
5. Instrumento según el programa General MIDI (teoria.instrumento_por_programa).
6. Nombres de pista válidos en Compás, a partir de los nombres del archivo.

Las pistas importadas terminan en el mismo compás completo, para que el código
generado no tenga compases incompletos ni pistas de distinta duración.
"""
import io
import re
from collections import defaultdict
from fractions import Fraction
from math import floor

import mido

from .diagnosticos import ADVERTENCIA, ERROR, INFO, Diagnostico
from .ir import Configuracion, Nota, Pieza, Pista
from .sintaxis import es_nombre_valido
from .teoria import (FIGURAS, INSTRUMENTOS, NOMBRES_BEMOLES, NOMBRES_SOSTENIDOS, PPQ,
                     instrumento_por_programa, normalizar)

CANAL_PERCUSION = 9
REJILLA = FIGURAS["semicorchea"]
TEMPO_MIDI_POR_DEFECTO = 120        # el estándar MIDI supone 120 negras por minuto

_LETRAS_PROPIAS = set("áéíóúüñ")
_LETRAS = {"C": "do", "D": "re", "E": "mi", "F": "fa", "G": "sol", "A": "la", "B": "si"}

# Perfiles de Krumhansl y Kessler: qué tanto pertenece cada grado a una tonalidad.
_PERFIL_MAYOR = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
_PERFIL_MENOR = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]


# ───────────────────────── Tonalidad ─────────────────────────

def tonalidad_de_armadura(clave):
    """Nombre de mido en key_signature -> (tónica, modo): 'Bb' -> ('sib', 'mayor')."""
    modo = "menor" if clave.endswith("m") else "mayor"
    letra, alteracion = clave[0], clave[1:].removesuffix("m")
    return _LETRAS[letra] + alteracion, modo


def nombre_de_tonica(clase, modo):
    """Clase de altura -> nombre de la tónica con la armadura más simple.
    (1, 'mayor') -> 'reb' (5 bemoles, no 7 sostenidos); (8, 'menor') -> 'sol#'."""
    mayor_relativa = clase if modo == "mayor" else (clase + 3) % 12
    sostenidos = mayor_relativa * 7 % 12
    return (NOMBRES_SOSTENIDOS if sostenidos <= 6 else NOMBRES_BEMOLES)[clase]


def _correlacion(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5
    return num / den if den else 0.0


def estimar_tonalidad(notas):
    """Algoritmo de Krumhansl-Schmuckler: correlaciona cuánto suena cada clase de
    altura (ponderada por duración) con el perfil de las 24 tonalidades."""
    histograma = [0] * 12
    for n in notas:
        histograma[n.altura % 12] += n.duracion
    if not any(histograma):
        return "do", "mayor"
    mejor = max(((_correlacion(histograma, perfil[-t:] + perfil[:-t]), t, modo)
                 for modo, perfil in (("mayor", _PERFIL_MAYOR), ("menor", _PERFIL_MENOR))
                 for t in range(12)),
                key=lambda c: c[0])
    _, tonica, modo = mejor
    return nombre_de_tonica(tonica, modo), modo


# ───────────────────────── Nombres ─────────────────────────

def nombre_valido(texto, respaldo):
    """'Mano derecha' -> 'mano_derecha'; 'la' -> 'pista_la'; '' -> respaldo."""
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


def _sin_repetir(nombre, usados):
    candidato, i = nombre, 2
    while candidato in usados:
        candidato, i = f"{nombre}_{i}", i + 1
    usados.add(candidato)
    return candidato


def _texto_limpio(texto):
    """Título o autor: sin comillas ni saltos de línea (no caben en una cadena de Compás)."""
    return " ".join(texto.replace('"', "'").split()) or None


# ───────────────────────── Lectura ─────────────────────────

def _absolutos(pista):
    ahora = 0
    for mensaje in pista:
        ahora += mensaje.time
        yield ahora, mensaje


class _Lector:
    def __init__(self, archivo, rejilla):
        self.archivo = archivo
        self.rejilla = rejilla
        self.diagnosticos = []
        self.ajustadas = 0

    def _diag(self, tipo, mensaje):
        self.diagnosticos.append(Diagnostico(tipo, mensaje))

    def _a_ticks(self, tick):
        """Tick del archivo -> tick de Compás en la rejilla (redondeo al más cercano)."""
        exacto = Fraction(tick * PPQ, self.archivo.ticks_per_beat)
        return floor(exacto / self.rejilla + Fraction(1, 2)) * self.rejilla, exacto

    # ── configuración ──

    def _primero_y_cambios(self, tipo, valor):
        eventos = sorted((t, valor(m)) for pista in self.archivo.tracks
                         for t, m in _absolutos(pista) if m.type == tipo)
        if not eventos:
            return None, 0
        distintos = [v for i, (_, v) in enumerate(eventos) if i == 0 or v != eventos[i - 1][1]]
        return eventos[0][1], len(distintos) - 1

    def configuracion(self, notas):
        config = Configuracion()

        tempo, cambios = self._primero_y_cambios("set_tempo", lambda m: m.tempo)
        config.tempo = max(1, round(mido.tempo2bpm(tempo))) if tempo else TEMPO_MIDI_POR_DEFECTO
        if cambios:
            self._diag(ADVERTENCIA, f"el tempo cambia {cambios} vez/veces en el archivo; Compás "
                                    f"tiene un solo tempo y se usa el primero ({config.tempo})")

        metrica, cambios = self._primero_y_cambios(
            "time_signature", lambda m: (m.numerator, m.denominator))
        if metrica:
            config.compas = metrica
        if cambios:
            self._diag(ADVERTENCIA, f"el compás cambia {cambios} vez/veces en el archivo; se usa "
                                    f"el primero ({config.compas[0]}/{config.compas[1]})")

        clave, cambios = self._primero_y_cambios("key_signature", lambda m: m.key)
        if clave:
            config.tonalidad = tonalidad_de_armadura(clave)
        else:
            config.tonalidad = estimar_tonalidad(notas)
            self._diag(INFO, "el archivo no indica la tonalidad; por las notas parece "
                             f"{' '.join(config.tonalidad)}")
        if cambios:
            self._diag(ADVERTENCIA, f"la tonalidad cambia {cambios} vez/veces en el archivo; "
                                    f"se usa la primera ({' '.join(config.tonalidad)})")

        config.titulo, config.autor = self._titulo_y_autor()
        return config

    def _titulo_y_autor(self):
        pistas = self.archivo.tracks
        titulo = autor = None
        # El título es el nombre de la primera pista si no tiene notas (pista director)
        # o si el archivo tiene una sola pista (tipo 0).
        if pistas and (len(pistas) == 1 or not any(m.type == "note_on" for m in pistas[0])):
            nombres = [m.name for m in pistas[0] if m.type == "track_name"]
            titulo = _texto_limpio(nombres[0]) if nombres else None
        for pista in pistas[:1]:
            for m in pista:
                if m.type == "text" and m.text.startswith("Autor: "):
                    autor = autor or _texto_limpio(m.text.removeprefix("Autor: "))
                elif m.type == "copyright":
                    autor = autor or _texto_limpio(m.text)
        return titulo, autor

    # ── instrumentos ──

    def _programas(self):
        """canal -> [(tick, programa)] de todo el archivo (puede estar en otra pista)."""
        programas = defaultdict(list)
        for pista in self.archivo.tracks:
            for t, m in _absolutos(pista):
                if m.type == "program_change":
                    programas[m.channel].append((t, m.program))
        for lista in programas.values():
            lista.sort()
        return programas

    @staticmethod
    def _programa_en(cambios, tick):
        vigente = [p for t, p in cambios if t <= tick]
        return vigente[-1] if vigente else (cambios[0][1] if cambios else 0)

    # ── notas ──

    def _notas_de(self, pista):
        """(canal) -> lista de (inicio, fin, altura, velocidad) en ticks del archivo."""
        abiertas = {}                         # (canal, altura) -> (inicio, velocidad)
        notas = defaultdict(list)
        ultimo = 0
        colgadas = 0
        for t, m in _absolutos(pista):
            ultimo = t
            if m.type not in ("note_on", "note_off"):
                continue
            clave = (m.channel, m.note)
            if clave in abiertas:             # note_off, o un nuevo ataque de la misma nota
                inicio, velocidad = abiertas.pop(clave)
                if t > inicio:
                    notas[m.channel].append((inicio, t, m.note, velocidad))
            if m.type == "note_on" and m.velocity > 0:
                abiertas[clave] = (t, m.velocity)
        for (canal, altura), (inicio, velocidad) in abiertas.items():
            colgadas += 1
            if ultimo > inicio:
                notas[canal].append((inicio, ultimo, altura, velocidad))
        if colgadas:
            self._diag(ADVERTENCIA, f"{colgadas} nota(s) sin note_off: terminan donde termina "
                                    f"su pista")
        return notas

    def _cuantizar(self, crudas):
        notas = {}
        for inicio, fin, altura, velocidad in crudas:
            a, exacto_a = self._a_ticks(inicio)
            b, exacto_b = self._a_ticks(fin)
            if b <= a:
                b = a + self.rejilla
            if (a, b) != (exacto_a, exacto_b):
                self.ajustadas += 1
            # Si dos notas iguales caen en el mismo instante, queda la más larga.
            if (a, altura) not in notas or notas[(a, altura)].duracion < b - a:
                notas[(a, altura)] = Nota(a, b - a, altura, velocidad)
        return sorted(notas.values(), key=lambda n: (n.inicio, n.altura))

    def pistas(self):
        programas = self._programas()
        # En un archivo de una sola pista (tipo 0) su nombre es el título, no el de una voz.
        con_nombre = len(self.archivo.tracks) > 1
        nombres_usados = set()
        pistas = []
        percusion = 0
        for pista_midi in self.archivo.tracks:
            nombre_midi = next((m.name for m in pista_midi if m.type == "track_name"), "")
            nombre_midi = nombre_midi if con_nombre else ""
            por_canal = self._notas_de(pista_midi)
            percusion += len(por_canal.pop(CANAL_PERCUSION, []))
            for canal in sorted(por_canal):
                crudas = por_canal[canal]
                primero = min(n[0] for n in crudas)
                programa = self._programa_en(programas[canal], primero)
                instrumento = instrumento_por_programa(programa)
                if INSTRUMENTOS[instrumento][0] != programa:
                    self._diag(INFO, f"el programa General MIDI {programa} no tiene instrumento "
                                     f"propio en Compás; se usa {instrumento}")
                if len({p for t, p in programas[canal] if t > primero} - {programa}):
                    self._diag(INFO, f"el canal {canal + 1} cambia de instrumento; se usa el "
                                     f"primero ({instrumento})")
                base = nombre_midi if len(por_canal) == 1 else f"{nombre_midi} {instrumento}"
                nombre = _sin_repetir(nombre_valido(base, instrumento), nombres_usados)
                pistas.append(Pista(nombre, instrumento, self._cuantizar(crudas)))
        if percusion:
            self._diag(ADVERTENCIA, f"se ignoraron {percusion} nota(s) de percusión (canal 10): "
                                    f"Compás no tiene batería")
        if self.ajustadas:
            self._diag(INFO, f"{self.ajustadas} nota(s) se ajustaron a la rejilla de semicorchea, "
                             f"la figura más corta de Compás")
        return pistas


def desde_midi(archivo, rejilla=REJILLA):
    """mido.MidiFile -> (Pieza | None, diagnósticos)."""
    if archivo.type == 2:
        return None, [Diagnostico(ERROR, "los archivos MIDI tipo 2 (secuencias independientes) "
                                         "no se pueden importar")]
    lector = _Lector(archivo, rejilla)
    pistas = lector.pistas()
    if not pistas:
        lector._diag(ERROR, "el archivo no tiene notas que importar")
        return None, lector.diagnosticos
    config = lector.configuracion([n for p in pistas for n in p.notas])
    # Todas las pistas terminan en el mismo compás completo.
    compas = config.ticks_por_compas
    fin = max(n.fin for p in pistas for n in p.notas)
    duracion = -(-fin // compas) * compas
    for p in pistas:
        p.duracion = duracion
    return Pieza(config, pistas), lector.diagnosticos


def desde_bytes(datos, rejilla=REJILLA):
    """Contenido de un .mid -> (Pieza | None, diagnósticos). Para el servidor."""
    try:
        archivo = mido.MidiFile(file=io.BytesIO(datos))
    except Exception as e:      # mido lanza errores de varios tipos con datos corruptos
        detalle = f" ({e})" if str(e) else ""
        return None, [Diagnostico(ERROR, f"no es un archivo MIDI válido{detalle}")]
    return desde_midi(archivo, rejilla)


def importar(ruta, rejilla=REJILLA):
    """Ruta .mid -> (Pieza | None, diagnósticos)."""
    with open(ruta, "rb") as f:
        return desde_bytes(f.read(), rejilla)
