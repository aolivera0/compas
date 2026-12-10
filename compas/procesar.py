"""Punto de entrada único: código Compás -> pieza + todos los diagnósticos.

Corre las tres etapas en orden y se detiene en la primera que tenga errores:
sintaxis (ANTLR), construcción de la IR y análisis semántico.
Lo usan la CLI y el servidor del editor.
"""
from .analizador import analizar
from .constructor_ir import construir_desde_texto
from .diagnosticos import hay_errores


def procesar(texto):
    """Devuelve (Pieza o None, diagnosticos). La pieza es None si hay errores de sintaxis.

    Si el constructor reporta errores, la pieza se devuelve igual (sin las partes
    que fallaron) pero no se analiza: así el editor puede seguir mostrando algo.
    """
    pieza, diagnosticos = construir_desde_texto(texto)
    if pieza is not None and not hay_errores(diagnosticos):
        diagnosticos += analizar(pieza)
    return pieza, diagnosticos
