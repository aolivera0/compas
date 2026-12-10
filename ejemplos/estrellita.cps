// Estrellita, ¿dónde estás? — melodía tradicional (dominio público).
// Muestra pistas con instrumentos distintos, repeticiones e intensidades por nota.

título "Estrellita, ¿dónde estás?"
autor "Tradicional"
tempo 100
compás 4/4
tonalidad do mayor

patrón a {
  do4:negra do4 sol4 sol4 | la4 la4 sol4:blanca |
  fa4:negra fa4 mi4 mi4   | re4 re4 do4:blanca  |
}

patrón b {
  sol4:negra sol4 fa4 fa4 | mi4 mi4 re4:blanca |
}

patrón bajo_a {
  do3:blanca@80 sol2@60 | fa3@75 do3@60 | fa3@75 do3@60 | sol2@70 do3@80 |
}

patrón bajo_b {
  do3:blanca@75 fa3@60 | do3@75 sol2@60 |
}

pista melodia (flauta) {
  dinámica mf
  a
  repetir 2 { b }
  a
}

pista bajo (contrabajo) {
  dinámica mp
  bajo_a
  repetir 2 { bajo_b }
  diminuendo pp { bajo_a }
}
