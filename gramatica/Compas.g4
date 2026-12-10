/*
 * Compás: lenguaje de dominio específico para escribir música como código.
 * Lenguajes de Programación 2026-2, Universidad Nacional de Colombia.
 *
 * Un programa es una lista de declaraciones: configuración global, patrones
 * reutilizables y pistas (voces que suenan al mismo tiempo).
 *
 *   tempo 100
 *   compás 4/4
 *   patrón frase { mi4:negra mi4 fa4 sol4 | }
 *   pista melodia (piano) { dinámica mf  frase  transponer(frase, +12) }
 *
 * Las palabras clave con tilde también se aceptan sin ella (compás/compas).
 */
grammar Compas;

// ───────────────────────── Estructura del programa ─────────────────────────

programa
    : declaracion* EOF
    ;

declaracion
    : configuracion
    | patron
    | pista
    ;

configuracion
    : ('titulo' | 'título') CADENA            # Titulo
    | 'autor' CADENA                          # Autor
    | 'tempo' NUM                             # Tempo
    | ('compas' | 'compás') NUM '/' NUM       # Metrica
    | 'tonalidad' TONICA modo                 # Tonalidad
    ;

modo
    : 'mayor'
    | 'menor'
    ;

patron
    : ('patron' | 'patrón') ID bloque
    ;

pista
    : 'pista' ID ('(' instrumento=ID ')')? bloque
    ;

bloque
    : '{' elemento* '}'
    ;

// ───────────────────────── Elementos musicales ─────────────────────────────

elemento
    : nota                                              # ElemNota
    | acorde                                            # ElemAcorde
    | silencio                                          # ElemSilencio
    | '|'                                               # Barra
    | 'repetir' NUM bloque                              # Repetir
    | ('dinamica' | 'dinámica') nivel                   # Dinamica
    | tipo=('crescendo' | 'diminuendo') nivel bloque    # Gradual
    | transformacion                                    # ElemTransformacion
    | ID                                                # UsoPatron
    ;

// do4   fa#3:corchea   sol4:blanca~negra   mi4:negra.>   re4@90
nota
    : ALTURA duracion? ligadura* articulacion? intensidad?
    ;

// [do3 mi3 sol3]:redonda   [do3@50 mi3 sol3@90]:blanca   [do3 sol3]:blanca@70
// El @ del acorde vale para todas sus notas, salvo las que traen su propio @.
acorde
    : '[' notaAcorde+ ']' duracion? ligadura* articulacion? intensidad?
    ;

notaAcorde
    : ALTURA intensidad?
    ;

silencio
    : 'silencio' duracion? ligadura*
    ;

duracion
    : ':' valor
    ;

// Una ligadura suma la duración a la nota anterior: do4:blanca~negra
ligadura
    : '~' valor
    ;

valor
    : figura puntillo='.'?
    ;

figura
    : 'redonda'
    | 'blanca'
    | 'negra'
    | 'corchea'
    | 'semicorchea'
    ;

// >  acento (+20 de velocidad)      ^  marcato (+30)
articulacion
    : '>'
    | '^'
    ;

// Velocidad MIDI exacta (1..127); manda sobre la dinámica y la articulación.
intensidad
    : '@' NUM
    ;

nivel
    : 'ppp' | 'pp' | 'p' | 'mp' | 'mf' | 'f' | 'ff' | 'fff'
    ;

// ───────────────────────── Transformaciones ────────────────────────────────

// Se pueden anidar: retrogradar(transponer(frase, +5))
transformacion
    : 'transponer' '(' musica ',' entero ')'      # Transponer
    | 'retrogradar' '(' musica ')'                # Retrogradar
    | 'invertir' '(' musica ')'                   # Invertir
    | 'aumentar' '(' musica ')'                   # Aumentar
    | 'disminuir' '(' musica ')'                  # Disminuir
    ;

musica
    : ID                  # MusicaPatron
    | bloque              # MusicaBloque
    | transformacion      # MusicaTransformada
    ;

entero
    : signo=('+' | '-')? NUM
    ;

// ───────────────────────── Léxico ──────────────────────────────────────────

// Nota con octava: do4, fa#3, sib2. Va antes de ID para ganar los empates.
ALTURA
    : NOMBRE_NOTA ALTERACION? [0-9]
    ;

// Nota sin octava, solo para la tonalidad: do, fa#, sib.
// Por eso los nombres de nota no pueden usarse como nombres de patrón o pista.
TONICA
    : NOMBRE_NOTA ALTERACION?
    ;

NUM
    : [0-9]+
    ;

CADENA
    : '"' ~["\r\n]* '"'
    ;

ID
    : LETRA (LETRA | [0-9])*
    ;

COMENTARIO_LINEA
    : '//' ~[\r\n]* -> skip
    ;

COMENTARIO_BLOQUE
    : '/*' .*? '*/' -> skip
    ;

ESPACIO
    : [ \t\r\n]+ -> skip
    ;

fragment NOMBRE_NOTA
    : 'do' | 're' | 'mi' | 'fa' | 'sol' | 'la' | 'si'
    ;

fragment ALTERACION
    : '#' | 'b'
    ;

fragment LETRA
    : [a-zA-Z_áéíóúüñÁÉÍÓÚÜÑ]
    ;
