# Semántica de Compás

Este documento fija qué significa cada construcción. Lo **implementa** el constructor
de la IR (`compas/constructor_ir.py`), lo **invierte** el generador de código
(`compas/generador.py`) y lo **verifica** el analizador (`compas/analizador.py`).
Si alguien necesita cambiar una regla, la cambia aquí primero y avisa al grupo.

Quién reporta cada diagnóstico: el constructor reporta lo que se sabe al leer el código
(patrones, intensidades, rangos MIDI, configuración, instrumentos, crescendos, pistas
repetidas). El analizador reporta lo que necesita la pieza completa (barras y compases,
registro del instrumento, pistas de duración distinta, notas fuera de la tonalidad).

El ejemplo `pruebas/datos/escala.cps` y su IR esperada `pruebas/datos/escala.json`
aplican estas reglas; si hay duda, manda ese par.

## Tiempo

- Unidad: ticks, 480 por negra. Redonda 1920, blanca 960, negra 480, corchea 240,
  semicorchea 120. El puntillo multiplica por 3/2. Una ligadura `~valor` suma su valor.
- Cada pista tiene su propio tiempo actual, que empieza en 0. Notas, acordes y
  silencios lo avanzan en su duración; las barras, `dinámica` y la configuración no.
- La duración de la pista (`Pista.duracion`) es el tiempo actual al terminar,
  incluidos los silencios finales.

## Duración heredada

- Una nota, acorde o silencio sin `:figura` usa la última figura **escrita antes en el
  mismo cuerpo** (la pista o el patrón donde está escrito el texto). Al empezar cada
  cuerpo, la figura heredada es `negra`.
- Los bloques internos (`repetir`, `crescendo`, `{ }` dentro de una transformación)
  continúan la secuencia del cuerpo que los contiene, en orden de lectura.
- Usar un patrón no cambia la figura heredada del que lo usa.
- Lo heredado es solo la figura con su puntillo; las ligaduras no se heredan.

## Patrones

- Un patrón se puede usar antes o después de su definición (primero se recogen todos).
- Usar un patrón expande su contenido en el tiempo actual de la pista.
- Error: patrón no definido, patrón definido dos veces, recursión entre patrones
  (`a` usa `b` y `b` usa `a`).
- Información: patrón definido y no usado.

## Intensidad (velocidad MIDI)

- Cada pista empieza en `mf` (80). Tabla: ppp 16, pp 33, p 49, mp 64, mf 80, f 96,
  ff 112, fff 126.
- `dinámica X` cambia la dinámica actual de la pista desde ese punto. Si está dentro de
  un patrón, el cambio sigue vigente después del patrón (como en una partitura).
  Un patrón usa la dinámica vigente **donde se usa**, no donde se define.
- `crescendo X { ... }` / `diminuendo X { ... }`: sean v0 la dinámica actual, v1 la de X
  y D la duración del bloque. Una nota que empieza en el instante t (relativo al bloque)
  tiene base `v0 + (v1 - v0) * t / D`, redondeada. Después del bloque la dinámica actual es X.
- Velocidad final de una nota:
  1. si tiene `@n` (propio, o del acorde que la contiene): n;
  2. si no: base + acento (`>` +20, `^` +30).
  Siempre se limita a 1..127.
  Si una nota tiene las dos cosas, se escribe primero la articulación: `do4>@90`.
- Error: `@0` o `@n` con n > 127.
- Advertencia: `crescendo` hacia una dinámica más suave o `diminuendo` hacia una más fuerte.

## Acordes

- Todas las notas del acorde empiezan juntas y duran lo mismo.
- El `@n` del acorde vale para las notas que no traen su propio `@`.
- La articulación del acorde se suma a todas sus notas que no tienen `@`.

## Barras `|`

- Una barra es una marca sin duración en el tiempo actual. Las barras son opcionales:
  sirven para que el analizador verifique.
- El analizador recorre las barras en orden. Cada tramo entre una barra y la anterior (o el
  inicio) debe durar **uno o varios compases completos** (`Configuracion.ticks_por_compas`).
  Si no, es un error que indica el número de compás y cuántos tiempos suma.
  Dos barras en el mismo instante cuentan como una.
- Después de la última barra (o en toda la pista, si no tiene barras), si el final no completa
  un compás: advertencia de último compás incompleto.
- Las barras dentro de patrones se comprueban donde el patrón se usa; el error se reporta una
  sola vez por barra escrita.

## Repeticiones y transformaciones

- `repetir n { ... }`: n >= 1 (error si n = 0).
- Las transformaciones actúan sobre un **fragmento**: las notas y barras de su
  argumento ya expandido, con tiempos relativos a su inicio, y su duración D
  (incluidos los silencios).
  - `transponer(f, n)`: suma n semitonos a cada altura.
  - `retrogradar(f)`: una nota con inicio i y fin e pasa a empezar en D - e; una
    barra en t pasa a D - t.
  - `invertir(f)`: altura a -> 2·a0 - a, donde a0 es la altura más grave entre las
    notas que empiezan primero.
  - `aumentar(f)` / `disminuir(f)`: multiplican tiempos y duraciones por 2 o 1/2.
    Error si `disminuir` deja una duración que no es entera.
- Las velocidades se calculan antes de transformar y se conservan.
- Las notas que pasan por `transponer` o `invertir` llevan `origen.transformada = true`: su
  altura ya no es la escrita en el código. El analizador no las revisa contra la tonalidad.
- Error: una altura transformada que queda fuera de 0..127.

## Configuración

- `tempo` (por defecto 100), `compás` (4/4), `tonalidad` (do mayor), `título`, `autor`.
  Es global aunque se escriba entre pistas. Si se repite: advertencia y gana la última.
- Advertencia: compás con denominador que no sea 1, 2, 4, 8 o 16.

## Pistas e instrumentos

- Sin instrumento: `piano`. Instrumento desconocido: información y se usa `piano`.
  Los nombres se comparan sin tildes ni mayúsculas (`Violín` = `violin`).
- Advertencia: nota fuera del registro del instrumento (`teoria.INSTRUMENTOS`).
- Advertencia: pistas de duración distinta.
- Información: notas fuera de la tonalidad (una vez por lugar del código). Si más de la cuarta
  parte de las notas están fuera, un solo mensaje que sugiere declarar la tonalidad.
- Los mensajes por nota (registro, tonalidad) salen una vez por lugar del código y a lo sumo
  5 por pista; el resto se resume en un mensaje.
- Error: dos pistas con el mismo nombre. Error: programa sin pistas.

## Compilación a MIDI

- Archivo MIDI tipo 1 con la resolución de la IR (480 ticks por negra): los tiempos no
  se redondean. La pista MIDI 0 lleva título, autor (como texto), tempo, compás y
  armadura; después, una pista MIDI por pista de Compás con su nombre y su
  `program_change` (`teoria.INSTRUMENTOS`).
- Cada pista usa su propio canal y se salta el 10, que en General MIDI es percusión.
  Advertencia: más de 15 pistas (algunas comparten canal y suenan con el mismo instrumento).
- La armadura sale de `teoria.armadura`: sostenidos o bemoles según la tónica escrita
  (`fa# mayor` = 6 sostenidos, `solb mayor` = 6 bemoles); las que no caben en 7 usan la
  enarmónica (`re# mayor` se escribe como mi bemol mayor).
- Dos notas de la misma altura que se pisan en una pista: la segunda vuelve a atacar y
  la nota suena hasta que termina la última. Una nota repetida (`do4 do4`) son dos ataques.
- Cada pista termina en su duración, incluidos los silencios finales.

## Importación de MIDI

- Se aceptan archivos tipo 0 y 1. Tipo 2, archivos dañados o sin notas: error.
- Una pista de Compás por cada par (pista MIDI, canal). El canal 10 (percusión) se ignora
  con una advertencia. `note_on` con velocidad 0 cierra la nota; un nuevo ataque de una
  nota que ya suena cierra la anterior; una nota sin `note_off` termina con su pista
  (advertencia).
- Los tiempos pasan a 480 ticks por negra y se ajustan a la rejilla de semicorchea, la
  figura más corta de Compás (información con cuántas notas se movieron). Una nota más
  corta que una semicorchea dura una semicorchea. Las velocidades se copian tal cual.
- Configuración: primer tempo (120 si no hay, como en MIDI), primer compás (4/4) y
  primera armadura. Si cambian durante la pieza, advertencia y se usa el primero. Sin
  armadura, la tonalidad se deduce con el algoritmo de Krumhansl-Schmuckler (información).
- Título: el nombre de la primera pista si no tiene notas, o el de la única pista en un
  archivo tipo 0. Autor: el texto `Autor: …` que escribe Compás o el `copyright`.
- Instrumento: por familia General MIDI (`teoria.instrumento_por_programa`); información
  si el programa no tiene instrumento propio en Compás o si el canal cambia de programa.
- Nombres de pista: el del archivo, en minúsculas, con `_` en vez de espacios y sin
  caracteres que Compás no admite; si es palabra clave o nombre de nota, `pista_…`; si
  se repite, `…_2`; si queda vacío, el nombre del instrumento.
- Todas las pistas terminan en el mismo compás completo.

## Generación de código

El generador (`generador.generar`) escribe código que, compilado, da las mismas notas
que la IR: mismos tiempos y alturas, y en modo `exacta` también las mismas velocidades.

- **Acordes y voces:** las notas con el mismo inicio y la misma duración forman un acorde.
  Si en una pista hay notas que se pisan sin formar acorde, se reparten en voces (el mínimo
  posible) y cada voz extra se escribe como otra pista: `piano`, `piano_voz2`, ...
  Un comentario al inicio del código lo avisa.
- **Compases:** los huecos se llenan con silencios, partidos en las barras. Una nota que
  cruza una barra no se parte (una ligadura une duraciones de la misma nota): esa barra se
  omite y el tramo abarca varios compases.
- **Duraciones:** una sola figura si existe (`blanca.`); si no, redondas ligadas para lo
  largo y la suma con menos figuras para el resto (`blanca.~corchea`). La redonda con
  puntillo solo se usa sola. Se omite la duración igual a la heredada.
- **Nombres de nota:** con bemoles en las tonalidades de bemoles, salvo la sensible de las
  menores (`do#` en re menor). Las notas por debajo de `do0` no se pueden escribir y se
  omiten (comentario).
- **Tiempos imposibles** (no enteros, o duraciones o silencios de menos de una
  semicorchea): toda la pieza se ajusta a la rejilla de semicorchea (comentario).
- **Intensidad:** cada tramo elige una `dinámica` según la mediana de sus velocidades y la
  conserva mientras sirva. En modo `legible` las notas más fuertes llevan `>` o `^`
  (las velocidades quedan aproximadas). En modo `exacta` se elige la dinámica que obliga
  a escribir menos `@n`, y cada nota lleva lo necesario (`>`, `^` o `@n`) para tener su
  velocidad exacta.
- **Patrones** (opcional): secuencias de hasta 8 compases que se repiten, en la misma pista
  o en otras. En cada paso se elige la que más texto ahorra. Si todas las apariciones van
  seguidas se escribe `repetir n { ... }` en el lugar; si no, un `patrón motivo_N`, y
  `repetir n { motivo_N }` donde se usa varias veces seguidas. Un patrón no contiene
  cambios de dinámica, y `repetir` solo agrupa vueltas con la misma dinámica.
- **Crescendo y diminuendo:** donde las velocidades suben o bajan poco a poco a lo largo
  de uno o varios tramos (hasta 8), se escribe `crescendo X { ... }` o `diminuendo X { ... }`
  (con `dinámica` antes si hace falta otra de partida), con la misma cuenta del constructor.
  Se acepta solo si: la segunda mitad del trozo va hacia X (al menos un cuarto del cambio),
  al menos la mitad de las notas siguen la rampa sin marcas, y escribe las velocidades mejor
  que una dinámica por tramo: en `exacta`, con menos `@n` y líneas de dinámica; en `legible`,
  a no más de 6 de cada velocidad, sin más acentos, y donde las dinámicas por tramo se
  alejan, cambian más de una vez o quedan más lejos. En `exacta` los crescendos y
  diminuendos de los ejemplos vuelven tal cual. Los patrones no entran ni salen de un
  crescendo.

## Origen de cada nota

Cada nota guarda la línea, la columna (desde 1) y la longitud del token `ALTURA` donde
está escrita, y si su altura cambió por una transformación (`transformada`). Si viene de un patrón, `patron` es el nombre del patrón más interno. El
editor lo usa para resaltar la nota que suena y para editar el código desde el piano roll.
