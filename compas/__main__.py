"""Interfaz de línea de comandos.

    python -m compas revisar  ejemplos/himno_alegria.cps
    python -m compas arbol    ejemplos/himno_alegria.cps
    python -m compas ir       ejemplos/himno_alegria.cps
    python -m compas compilar ejemplos/himno_alegria.cps -o himno.mid
    python -m compas importar cancion.mid -o cancion.cps
    python -m compas importar cancion.mid --ir
    python -m compas servidor
"""
import argparse
import json
import sys

from .diagnosticos import hay_errores
from .procesar import procesar
from .sintaxis import arbol_como_texto, parsear


def _leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return f.read()


def _mostrar(diagnosticos, ruta):
    for d in diagnosticos:
        print(f"{ruta}: {d}", file=sys.stderr)


def cmd_revisar(args):
    _, diagnosticos = procesar(_leer(args.archivo))
    _mostrar(diagnosticos, args.archivo)
    if hay_errores(diagnosticos):
        return 1
    print(f"{args.archivo}: sin errores")
    return 0


def cmd_ir(args):
    pieza, diagnosticos = procesar(_leer(args.archivo))
    _mostrar(diagnosticos, args.archivo)
    if hay_errores(diagnosticos):
        return 1
    print(json.dumps(pieza.a_json(), ensure_ascii=False, indent=None if args.compacto else 2))
    return 0


def cmd_arbol(args):
    arbol, diagnosticos = parsear(_leer(args.archivo))
    _mostrar(diagnosticos, args.archivo)
    print(arbol_como_texto(arbol))
    return 1 if hay_errores(diagnosticos) else 0


def cmd_compilar(args):
    from .midi_salida import exportar
    pieza, diagnosticos = procesar(_leer(args.archivo))
    _mostrar(diagnosticos, args.archivo)
    if hay_errores(diagnosticos):
        return 1
    ruta = args.salida or args.archivo.rsplit(".", 1)[0] + ".mid"
    _mostrar(exportar(pieza, ruta), args.archivo)
    notas = sum(len(p.notas) for p in pieza.pistas)
    print(f"{ruta}: {len(pieza.pistas)} pista(s), {notas} notas")
    return 0


def cmd_importar(args):
    from .midi_entrada import importar
    pieza, diagnosticos = importar(args.archivo)
    _mostrar(diagnosticos, args.archivo)
    if pieza is None:
        return 1
    if args.ir:
        print(json.dumps(pieza.a_json(), ensure_ascii=False, indent=2))
        return 0
    from .generador import generar
    codigo = generar(pieza, detectar_patrones=not args.sin_patrones, intensidad=args.intensidad)
    ruta = args.salida or args.archivo.rsplit(".", 1)[0] + ".cps"
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(codigo)
    patrones = codigo.count("\npatrón ")
    print(f"{ruta}: {codigo.count(chr(10))} líneas, {patrones} patrón(es)")
    return 0


def cmd_servidor(args):
    from .servidor import app
    print(f"Editor de Compás en http://127.0.0.1:{args.puerto}/  (Ctrl+C para salir)")
    app.run(host="127.0.0.1", port=args.puerto, debug=args.depurar)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="compas", description="Procesador del lenguaje Compás")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("revisar", help="busca errores en un programa Compás")
    s.add_argument("archivo")
    s.set_defaults(func=cmd_revisar)

    s = sub.add_parser("arbol", help="muestra el árbol sintáctico")
    s.add_argument("archivo")
    s.set_defaults(func=cmd_arbol)

    s = sub.add_parser("ir", help="muestra la representación intermedia en JSON")
    s.add_argument("archivo")
    s.add_argument("--compacto", action="store_true", help="JSON en una sola línea")
    s.set_defaults(func=cmd_ir)

    s = sub.add_parser("compilar", help="convierte un programa Compás en MIDI")
    s.add_argument("archivo")
    s.add_argument("-o", "--salida")
    s.set_defaults(func=cmd_compilar)

    s = sub.add_parser("importar", help="convierte un archivo MIDI en código Compás")
    s.add_argument("archivo")
    s.add_argument("-o", "--salida")
    s.add_argument("--intensidad", choices=["legible", "exacta"], default="legible",
                   help="legible: dinámicas y acentos; exacta: además @n en cada velocidad")
    s.add_argument("--sin-patrones", action="store_true",
                   help="no convierte los compases repetidos en patrones")
    s.add_argument("--ir", action="store_true",
                   help="muestra la representación intermedia en JSON en vez de generar código")
    s.set_defaults(func=cmd_importar)

    s = sub.add_parser("servidor", help="abre el editor web con piano roll")
    s.add_argument("--puerto", type=int, default=5000)
    s.add_argument("--depurar", action="store_true",
                   help="recarga al cambiar el código y muestra los errores en el navegador "
                        "(solo para desarrollar)")
    s.set_defaults(func=cmd_servidor)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except NotImplementedError as e:
        print(f"Todavía no está implementado: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
