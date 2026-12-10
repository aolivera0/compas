// Programa pequeño con su IR esperada en escala.json (sin los campos "origen").
// Sirve de contrato: el constructor de la IR debe producir exactamente ese JSON,
// y mientras tanto el MIDI y el editor pueden trabajar con el JSON.

título "Escala"
tempo 120
compás 4/4
tonalidad do mayor

pista melodia (piano) {
  dinámica mf
  do4:negra re4 mi4 fa4 | sol4 la4 si4 do5 |
  crescendo f { do5:corchea si4 la4 sol4 fa4 mi4 re4 do4 } |
  do4:blanca> silencio |
}

pista bajo (contrabajo) {
  dinámica p
  do3:redonda | sol2 |
  [do3 sol3]:blanca@70 [fa2 do3]@70 |
  do3:blanca silencio |
}
