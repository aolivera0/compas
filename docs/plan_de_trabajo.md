# Plan de trabajo en paralelo

**Entrega y sustentación: lunes 14 de diciembre de 2026.** El zip se sube a Dropbox
antes de la sustentación: 5 minutos de presentación y 3 de demostración.

## Idea central: tres frentes que no se bloquean

Las tres partes se comunican solo por la **representación intermedia** (IR, `compas/ir.py`)
y su formato JSON. Ese contrato ya está escrito y probado. Cada persona trabaja contra él
desde el primer día, sin esperar a las demás:

```
          Persona 1: núcleo del lenguaje                Persona 2: MIDI y generador
 .cps ──► ANTLR ──► constructor_ir ──► IR ──────────────► midi_salida ──► .mid
                    transformaciones    ▲   ▲            midi_entrada ◄── .mid
                    analizador          │   └──────────── generador ──► .cps
                                        │
                                  JSON  │  Persona 3: editor web
                                        └──► servidor (Flask) ◄──► piano roll + editor de código
```

Documentos del contrato (léanlos todos antes de empezar):

| Documento | Qué fija |
|---|---|
| `docs/semantica.md` | Qué significa cada construcción: tiempos, herencia, dinámicas, transformaciones, barras, errores |
| `docs/formato_json.md` | El JSON de la IR, los diagnósticos y las rutas del servidor |
| `pruebas/datos/escala.cps` + `escala.json` | Un programa y su IR exacta: el ejemplo que manda si hay dudas |
| `compas/ir.py`, `compas/teoria.py`, `compas/diagnosticos.py` | Las clases y constantes compartidas |

**Cómo no esperar a los demás:**
- La persona 2 prueba el MIDI con `escala.json` (`Pieza.desde_json`), sin el constructor.
- La persona 3 dibuja el piano roll con `escala.json` y hace que el servidor responda
  con ese archivo mientras `construir` o `generar` lancen `NotImplementedError`.
- La persona 1 prueba el constructor comparando su salida con `escala.json`.

## Reparto

Cada persona es **dueña** de sus archivos: los demás no los editan sin avisar.

### Persona 1 — Núcleo del lenguaje
**Archivos:** `gramatica/Compas.g4` (única persona que la cambia), `compas/constructor_ir.py`,
`compas/transformaciones.py`, `compas/analizador.py`, `pruebas/probar_constructor.py`,
`pruebas/probar_analizador.py`, `pruebas/semantica/`.

- [x] **Jue 10** — Constructor básico: configuración, pistas, notas, figuras, puntillos,
      ligaduras, silencios, acordes, duración heredada.
- [x] **Vie 11 (mañana)** — Patrones (con tabla previa y detección de recursión), `repetir`,
      `Origen` de cada nota, barras. **Hito 1:** `escala.cps` produce `escala.json`.
- [x] **Vie 11 (tarde)** — Dinámicas, crescendo/diminuendo, acentos, `@n`; las cinco
      transformaciones sobre fragmentos.
- [x] **Sáb 12** — Analizador: barras/compases, rango del instrumento, intensidades,
      pistas desiguales, tonalidad, patrones sin usar, configuración repetida. Casos en
      `pruebas/semantica/*.cps` con su `.esperado`.
- [ ] **Dom 13** — Pruebas de los tres ejemplos; diapositivas del lenguaje y del análisis.

### Persona 2 — MIDI y generador de código
**Archivos:** `compas/midi_salida.py`, `compas/midi_entrada.py`, `compas/generador.py`,
`pruebas/probar_midi.py`, `pruebas/probar_midi_entrada.py`, `pruebas/probar_generador.py`, `ejemplos/midi/`, `empaquetar.sh`.

- [x] **Jue 10** — `midi_salida`: `escala.json` → `.mid` (tipo 1, tempo, compás, tonalidad,
      instrumento por pista). Escucharlo para comprobarlo.
- [x] **Vie 11** — `midi_entrada`: `.mid` → IR (emparejar note_on/off, convertir PPQ,
      cuantizar, tempo, compás, tonalidad, instrumento, ignorar canal 10).
      **Hito 1:** `python -m compas compilar pruebas/datos/escala.cps` produce un MIDI correcto.
- [x] **Sáb 12** — `generador`: IR → código Compás (compases, ligaduras en las barras,
      acordes, silencios, figuras, nombres según la tonalidad, omitir duraciones repetidas,
      dinámicas legibles). Luego, detección de compases repetidos → patrones.
- [ ] **Dom 13** — ~~Prueba de ida y vuelta (`.cps → .mid → .cps → .mid`, mismas notas)~~
      (hecha, en `probar_generador.py`); ~~2 MIDI de dominio público en `ejemplos/midi/`~~
      (hechos con `ejemplos/midi/crear.py`; el `.cps` lo genera `empaquetar.sh`); ~~`empaquetar.sh` que arma el zip~~ (hecho);
      diapositivas de MIDI y pruebas.

### Persona 3 — Editor web y servidor
**Archivos:** `compas/servidor.py`, `pruebas/probar_servidor.py`, `web/` (todo), `docs/presentacion.*`.

- [x] **Jue 10 (servidor)** — Servidor Flask con las rutas de `docs/formato_json.md`, ya
      conectadas a la implementación real (pruebas en `pruebas/probar_servidor.py`).
- [x] **Jue 10 (editor)** — Página con editor de código (textarea) y piano roll en
      `<canvas>` que dibuja `escala.json`: teclado lateral, rejilla, compases, colores por pista.
- [x] **Vie 11** — Edición en el piano roll (agregar, mover, alargar, borrar, rejilla de
      semicorchea). Sincronización: código → `/compilar` (espera de 250 ms tras la última
      tecla) y piano roll → `/generar`, con bandera de origen para no hacer bucles.
- [x] **Sáb 12** — Reproducción con Web Audio (sintetizador propio en `web/sonido.js`, sin
      depender de internet en la sustentación) y cursor; resaltar en el código la nota que suena;
      diagnósticos (subrayado en el código, notas en rojo, compases sombreados);
      botones de importar y exportar MIDI. Si sobra tiempo: carril de velocidades.
- [ ] **Dom 13** — Pulir; armar la presentación completa; guion de la demostración.

## Hitos de integración

| Cuándo | Hito | Cómo se comprueba |
|---|---|---|
| **Vie 11, 18:00** | Compilación de punta a punta | `python -m compas compilar pruebas/datos/escala.cps` genera un MIDI que suena bien |
| **Sáb 12, 18:00** | Editor conectado de verdad | El editor usa `/compilar` y `/generar` reales; importar un MIDI muestra notas y código |
| **Dom 13, 18:00** | **Congelamiento** | Solo se corrigen errores. Pruebas en verde, zip armado, demostración ensayada |
| **Lun 14, 9:00** | Entrega | Zip subido a Dropbox |

Reunión corta (10 minutos) cada día a las 9:00 y a las 21:00: qué terminé, qué sigue,
qué me bloquea.

## Flujo con Git

```bash
git switch main && git pull
git switch -c p1/constructor-ir          # rama por tarea: p1/, p2/ o p3/
# ... trabajar y hacer commits pequeños ...
./pruebas/correr_todas.sh                 # todo en verde antes de subir
git push -u origin p1/constructor-ir
gh pr create --fill                       # o desde la página de GitHub
```

- Nadie sube directo a `main`: todo entra por pull request.
- Otra persona revisa el pull request (basta una mirada rápida) y se fusiona con *squash*.
- Si se cambia la gramática: `./generar_parser.sh` y subir los archivos de
  `compas/generado/` **en el mismo commit**.
- Archivos compartidos (`ir.py`, `teoria.py`, `diagnosticos.py`, `__main__.py`, `README.txt`,
  `docs/`): cambios pequeños y avisando en el grupo antes de hacerlos.
- Si una regla de `docs/semantica.md` no alcanza, se decide en el grupo, se cambia el
  documento y después el código.

## Pruebas

Cada módulo tiene su `pruebas/probar_<modulo>.py`, que termina con código distinto de 0 si
algo falla. `pruebas/correr_todas.sh` los corre todos. Pruebas mínimas:

| Módulo | Prueba |
|---|---|
| sintaxis | Ejemplos sin errores; `pruebas/errores/*.cps` con sus mensajes `.esperado` (ya existe) |
| constructor | `escala.cps` → igual a `escala.json` (sin `origen`); los tres ejemplos se construyen sin errores |
| analizador | `pruebas/semantica/*.cps` → mensajes `.esperado` |
| MIDI | `escala.json` → `.mid` → IR igual a la original |
| generador | Ida y vuelta: código → IR → código → IR, con la misma IR |

Para la presentación (sección "Pruebas y validación") anoten: número de casos, ejemplos
de ida y vuelta, y cuántas líneas produce el generador para un MIDI real.

## Entrega (según el PDF)

Zip llamado `Compas_usuario1_usuario2_usuario3.zip` (usuarios UNAL) con:

1. `gramatica/Compas.g4`
2. Código fuente (`compas/`, `web/`)
3. Ejemplos de entrada y salida (`ejemplos/`: `.cps`, `.mid` generados, MIDI importados)
4. `README.txt` con compilación y uso (actualizarlo al final, quitar los "pendiente")
5. Presentación (PDF) con: título y autores; introducción (motivación, antecedentes,
   objetivo); propuesta; implementación; pruebas y validación; conclusiones y trabajo
   futuro; referencias

`./empaquetar.sh usuario1 usuario2 usuario3` arma el zip desde el último commit y no lo
arma si alguna prueba falla o si falta algo de esta lista: la presentación en
`docs/presentacion.pdf` (en git), MIDI en `ejemplos/midi/`, los integrantes en el README o
algún "(pendiente)". `./empaquetar.sh -f ...` arma uno de ensayo igual.

## Presentación (5 min) y demostración (3 min)

| Diapositiva | Responsable |
|---|---|
| Título, motivación, antecedentes (LilyPond, ABC, Alda, Sonic Pi, music21), objetivo | Persona 3 |
| Propuesta: el lenguaje y la arquitectura | Persona 1 |
| Implementación: gramática, IR, análisis y transformaciones | Persona 1 |
| Implementación: compilar y descompilar MIDI | Persona 2 |
| Implementación: editor bidireccional | Persona 3 |
| Pruebas y validación | Persona 2 |
| Conclusiones, trabajo futuro, referencias | Todos |

Guion de la demostración: dibujar notas y ver el código → error de compás en el código,
visible en las dos vistas → importar un MIDI y ver los patrones detectados → reproducir
→ exportar.

## Si el tiempo no alcanza (recortar en este orden)

1. Carril de velocidades del piano roll.
2. Detección de patrones en el generador (el código sale plano, pero correcto).
3. Resaltar en el código la nota que suena.
4. Notas fuera de la tonalidad y crescendo con dirección equivocada en el analizador.
5. Botones de transformación en el editor.

**No se recorta:** gramática, constructor, análisis de compases, exportar MIDI, piano roll
sincronizado con el código, README y presentación.
