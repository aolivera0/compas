COMPÁS
Lenguaje de dominio específico y editor bidireccional para componer,
analizar y transformar música como código.

Lenguajes de Programación 2026-2 - Universidad Nacional de Colombia
Integrantes: Angel H. Olivera Pinzón, Santiago Suaza Montalvo, Juan Felipe Pastrana Ramirez


1. REQUISITOS
-------------
- Python 3.10 o superior.
- Java 11 o superior, solo si se modifica la gramática y hay que regenerar el parser.


2. INSTALACIÓN
--------------
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt

El parser ya está generado en compas/generado/. Si se cambia gramatica/Compas.g4:

    ./generar_parser.sh


3. USO
------
    .venv/bin/python -m compas revisar  ejemplos/himno_alegria.cps   # errores, advertencias e info
    .venv/bin/python -m compas arbol    ejemplos/himno_alegria.cps   # árbol sintáctico
    .venv/bin/python -m compas ir       ejemplos/himno_alegria.cps   # representación intermedia (JSON)
    .venv/bin/python -m compas compilar ejemplos/himno_alegria.cps   # -> himno_alegria.mid
    .venv/bin/python -m compas importar cancion.mid                  # -> cancion.cps con patrones
    .venv/bin/python -m compas importar cancion.mid --intensidad exacta   # con @n: mismas velocidades
    .venv/bin/python -m compas importar cancion.mid --ir             # IR importada (JSON)
    .venv/bin/python -m compas servidor                              # editor en http://127.0.0.1:5000/

Pruebas:

    ./pruebas/correr_todas.sh

Editor en línea (Render, plan gratis): en render.com, New > Blueprint, elegir este
repositorio y aceptar; render.yaml ya tiene la configuración (gunicorn) y cada push a
main vuelve a publicar. El plan gratis se apaga tras unos 15 minutos sin visitas: la
primera visita después tarda cerca de un minuto en responder.

Zip de la entrega (con los usuarios UNAL de los integrantes):

    ./empaquetar.sh usuario1 usuario2 usuario3     # -> Compas_usuario1_usuario2_usuario3.zip

El script corre las pruebas, genera las salidas de los ejemplos (ejemplos/salidas/
y los .cps de ejemplos/midi/), revisa que esté todo lo que pide el enunciado y prueba
el zip descomprimido. Con -f arma un zip de ensayo aunque falte algo.


4. EL LENGUAJE EN UNA PÁGINA
----------------------------
    título "Himno de la Alegría"       configuración global
    tempo 108                          negras por minuto
    compás 4/4
    tonalidad do mayor

    patrón frase {                     música reutilizable
      mi4:negra mi4 fa4 sol4 |         nota = nombre + alteración (# b) + octava
    }                                  la duración se hereda de la nota anterior

    pista melodia (piano) {            voces que suenan al mismo tiempo
      dinámica mf                      ppp pp p mp mf f ff fff
      frase                            usar un patrón
      do4:negra. re4:corchea           puntillo
      sol4:blanca~negra                ligadura
      [do3 mi3 sol3]:redonda           acorde
      [do3 sol3]:blanca@70             acorde con velocidad para todas sus notas
      silencio:blanca
      do4>  do4^  do4@90  do4>@90      acento (+20), marcato (+30), velocidad exacta
      repetir 2 { frase }
      crescendo f { frase }            también diminuendo
      transponer(frase, +12)           también retrogradar, invertir, aumentar, disminuir
      retrogradar(transponer({ do4 re4 }, -5))
      |                                barra: se verifica que aquí empiece un compás
    }

Comentarios con // y /* */. Las palabras clave con tilde se aceptan también
sin ella (compás / compas). Los nombres de nota (do, re, ..., sib) están
reservados y no pueden usarse como nombres de patrón o de pista.


5. ESTRUCTURA
-------------
    gramatica/Compas.g4        gramática ANTLR 4
    compas/generado/           lexer, parser y visitor generados por ANTLR
    compas/sintaxis.py         análisis léxico y sintáctico, errores en español
    compas/teoria.py           figuras, alturas, tonalidades, dinámicas, instrumentos
    compas/ir.py               representación intermedia y su formato JSON
    compas/diagnosticos.py     errores y advertencias de todas las etapas
    compas/constructor_ir.py   visitor: árbol -> IR
    compas/transformaciones.py transponer, retrogradar, ...
    compas/analizador.py       análisis semántico: compases, registro, tonalidad
    compas/procesar.py         sintaxis + constructor + analizador en un solo paso
    compas/midi_salida.py      IR -> MIDI tipo 1
    compas/midi_entrada.py     MIDI -> IR (tipo 0 y 1)
    compas/generador.py        IR -> código Compás (voces, patrones)
    compas/servidor.py         servidor Flask del editor (rutas en docs/formato_json.md)
    web/                       editor: código + piano roll + sonido (Web Audio, sin internet)
                               con ayuda integrada (botón Ayuda o F1)
    ejemplos/                  programas de ejemplo; en el zip, también ejemplos/salidas/
                               (.mid y .json generados) y los .cps de ejemplos/midi/
    ejemplos/midi/             dos MIDI de obras de dominio público (Minueto en sol y
                               Greensleeves), escritos con mido por crear.py, para importar
    empaquetar.sh              arma el zip de la entrega
    render.yaml                despliegue del editor en Render (ver USO)
    pruebas/                   pruebas automáticas y casos con errores
    docs/formato_json.md       formato de intercambio entre el editor y Python
    docs/presentacion.pdf      diapositivas de la sustentación; se rehacen con
                               python3 docs/presentacion/construir.py (necesita Playwright)
    docs/presentacion/guion.md quién expone cada parte, qué dice y cuánto tarda
                               (5 min de presentación y 3 de demostración)
    docs/semantica.md          qué significa cada construcción del lenguaje
    docs/plan_de_trabajo.md    reparto del trabajo, hitos y flujo con Git
