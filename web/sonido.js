// Reproducción con Web Audio, sin bibliotecas (la sustentación puede no tener internet).
// Cada instrumento es un oscilador con filtro y envolvente: no suena como el real,
// pero se distinguen las voces y se oyen las intensidades.

// onda, frecuencia de corte del filtro, ataque (s); percusivos: caída (s); sostenidos:
// nivel sostenido y relajación (s); vibrato en Hz.
const TIMBRES = {
  piano:       { onda: "triangle", corte: 4200, ataque: 0.004, caida: 1.4 },
  marimba:     { onda: "sine",     corte: 6000, ataque: 0.002, caida: 0.45 },
  guitarra:    { onda: "triangle", corte: 2800, ataque: 0.003, caida: 0.9 },
  bajo:        { onda: "triangle", corte: 900,  ataque: 0.004, caida: 1.1 },
  organo:      { onda: "square",   corte: 2200, ataque: 0.01,  sostenido: 0.7,  relajacion: 0.06 },
  violin:      { onda: "sawtooth", corte: 2600, ataque: 0.06,  sostenido: 0.8,  relajacion: 0.12, vibrato: 5.5 },
  viola:       { onda: "sawtooth", corte: 2100, ataque: 0.06,  sostenido: 0.8,  relajacion: 0.12, vibrato: 5 },
  violonchelo: { onda: "sawtooth", corte: 1500, ataque: 0.07,  sostenido: 0.8,  relajacion: 0.15, vibrato: 4.5 },
  contrabajo:  { onda: "sawtooth", corte: 800,  ataque: 0.05,  sostenido: 0.8,  relajacion: 0.15 },
  coro:        { onda: "triangle", corte: 1700, ataque: 0.12,  sostenido: 0.85, relajacion: 0.25, vibrato: 4 },
  trompeta:    { onda: "sawtooth", corte: 3200, ataque: 0.03,  sostenido: 0.75, relajacion: 0.08 },
  trombon:     { onda: "sawtooth", corte: 1800, ataque: 0.04,  sostenido: 0.75, relajacion: 0.1 },
  saxofon:     { onda: "square",   corte: 2000, ataque: 0.03,  sostenido: 0.75, relajacion: 0.08, vibrato: 5 },
  oboe:        { onda: "sawtooth", corte: 2400, ataque: 0.03,  sostenido: 0.8,  relajacion: 0.08 },
  clarinete:   { onda: "square",   corte: 1400, ataque: 0.03,  sostenido: 0.8,  relajacion: 0.08 },
  flauta:      { onda: "sine",     corte: 5000, ataque: 0.05,  sostenido: 0.85, relajacion: 0.1,  vibrato: 5 },
};

const ADELANTO = 0.25;      // s que se programan por adelantado
const CADA = 0.05;          // s entre rondas de programación

function frecuencia(altura) { return 440 * 2 ** ((altura - 69) / 12); }

export class Sonido {
  constructor() {
    this.ctx = null;
    this.activas = new Set();
    this.reproduccion = null;
  }

  iniciar() {
    if (!this.ctx) {
      this.ctx = new AudioContext();
      this.salida = this.ctx.createGain();
      this.salida.gain.value = 0.3;
      const compresor = this.ctx.createDynamicsCompressor();
      this.salida.connect(compresor).connect(this.ctx.destination);
    }
    if (this.ctx.state === "suspended") this.ctx.resume();
  }

  /** Programa una nota entre los instantes inicio y fin (segundos del AudioContext). */
  nota(altura, velocidad, inicio, fin, instrumento) {
    const ctx = this.ctx;
    const timbre = TIMBRES[instrumento] || TIMBRES.piano;
    const pico = 0.5 * ((velocidad ?? 80) / 127) ** 1.5;
    const osc = ctx.createOscillator();
    osc.type = timbre.onda;
    osc.frequency.value = frecuencia(altura);
    const filtro = ctx.createBiquadFilter();
    filtro.type = "lowpass";
    filtro.frequency.value = Math.min(timbre.corte, frecuencia(altura) * 8 + 400);
    const env = ctx.createGain();
    env.gain.setValueAtTime(0, inicio);
    env.gain.linearRampToValueAtTime(pico, inicio + timbre.ataque);
    let final;
    if (timbre.caida) {
      env.gain.setTargetAtTime(0, inicio + timbre.ataque, timbre.caida / 4);
      env.gain.setTargetAtTime(0, Math.max(fin, inicio + timbre.ataque), 0.03);
      final = Math.min(fin + 0.2, inicio + timbre.ataque + timbre.caida * 1.5);
    } else {
      env.gain.setTargetAtTime(pico * timbre.sostenido, inicio + timbre.ataque, 0.08);
      env.gain.setTargetAtTime(0, Math.max(fin, inicio + timbre.ataque), timbre.relajacion / 3);
      final = fin + timbre.relajacion * 2;
    }
    osc.connect(filtro).connect(env).connect(this.salida);
    const nodos = [osc];
    if (timbre.vibrato && fin - inicio > 0.25) {
      const lfo = ctx.createOscillator();
      const cuanto = ctx.createGain();
      lfo.frequency.value = timbre.vibrato;
      cuanto.gain.value = frecuencia(altura) * 0.005;
      lfo.connect(cuanto).connect(osc.frequency);
      lfo.start(inicio + 0.15);
      lfo.stop(final);
      nodos.push(lfo);
    }
    osc.start(inicio);
    osc.stop(Math.max(final, inicio + 0.05));
    for (const n of nodos) {
      n.comienzo = inicio;            // para saber, al cambiar la pieza, qué no ha sonado
      this.activas.add(n);
      n.onended = () => { this.activas.delete(n); n.disconnect(); };
    }
    osc.onended = () => { this.activas.delete(osc); osc.disconnect(); filtro.disconnect(); env.disconnect(); };
  }

  /** Una nota corta, al poner o mover notas en el rollo. */
  escuchar(altura, instrumento) {
    this.iniciar();
    const t = this.ctx.currentTime + 0.01;
    this.nota(altura, 90, t, t + 0.3, instrumento);
  }

  /** Toca la pieza desde el tick `desde`. */
  tocar(pieza, desde = 0) {
    this.iniciar();
    this.detener();
    this.programarDesde(pieza, desde, this.ctx.currentTime + 0.08, false);
  }

  /**
   * Cambia la pieza mientras suena (se editó el código o el rollo): lo que ya empezó
   * termina como estaba y lo que falta se vuelve a programar con las notas y el tempo
   * nuevos, desde el mismo punto de la pieza. Así un cambio se oye sin volver a tocar.
   */
  cambiar(pieza) {
    const r = this.reproduccion;
    if (!r) return;
    const corte = Math.max(this.ctx.currentTime + 0.03, r.t0);
    const desde = r.desde + (corte - r.t0) / r.spt;
    clearInterval(r.temporizador);
    for (const n of this.activas) {
      if (n.comienzo >= corte) { try { n.stop(); } catch { /* ya terminó */ } }
    }
    this.programarDesde(pieza, desde, corte, true);
  }

  /**
   * Programa las notas desde el tick `desde`, que suena en el instante t0. Con
   * `soloNuevas`, omite las que empezaron antes (siguen sonando de la versión anterior).
   */
  programarDesde(pieza, desde, t0, soloNuevas) {
    const ppq = pieza.config.ppq || 480;
    const spt = 60 / ((pieza.config.tempo || 100) * ppq);        // segundos por tick
    const eventos = pieza.pistas
      .flatMap((p) => p.notas.map((n) => ({ ...n, instrumento: p.instrumento })))
      .filter((n) => (soloNuevas ? n.inicio >= desde : n.inicio + n.duracion > desde))
      .sort((a, b) => a.inicio - b.inicio);
    const fin = Math.max(desde, ...pieza.pistas.map((p) => p.duracion || 0),
                         ...eventos.map((n) => n.inicio + n.duracion));
    let i = 0;
    const programar = () => {
      const limite = this.ctx.currentTime + ADELANTO;
      while (i < eventos.length) {
        const n = eventos[i];
        const inicio = t0 + (Math.max(n.inicio, desde) - desde) * spt;
        if (inicio > limite) break;
        this.nota(n.altura, n.velocidad, inicio, t0 + (n.inicio + n.duracion - desde) * spt, n.instrumento);
        i++;
      }
    };
    programar();
    this.reproduccion = { t0, desde, spt, fin, temporizador: setInterval(programar, CADA * 1000) };
  }

  /** Tick que está sonando, o null si no se está tocando. */
  get tick() {
    const r = this.reproduccion;
    if (!r) return null;
    return r.desde + Math.max(0, this.ctx.currentTime - r.t0) / r.spt;
  }

  get terminado() { return this.reproduccion !== null && this.tick >= this.reproduccion.fin; }

  segundos(tick) { return this.reproduccion ? tick * this.reproduccion.spt : 0; }

  detener() {
    if (this.reproduccion) clearInterval(this.reproduccion.temporizador);
    this.reproduccion = null;
    for (const n of this.activas) { try { n.stop(); } catch { /* ya terminó */ } }
    this.activas.clear();
  }
}
