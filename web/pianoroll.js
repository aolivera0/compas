// Piano roll en <canvas>, dibujado como un rollo de pianola: las notas son
// perforaciones en el papel. Teclado a la izquierda, regla de compases arriba.
//
// Edición (sobre la pieza que se le pasa; avisa con eventos.alEditar al soltar):
//   clic en el papel          nota nueva en la pista elegida (figura de "Nota nueva")
//   arrastrar una nota        moverla (tiempo y altura, en la rejilla de semicorchea)
//   arrastrar su borde derecho  alargarla o acortarla
//   doble clic / Suprimir     borrarla
//   flechas arriba y abajo    subirla o bajarla un semitono (Mayús: una octava)
//   clic en la regla          poner el punto desde donde se toca
//   clic en el teclado        escuchar la nota
// Navegación:
//   barra de recorrido (abajo)  la pieza entera en pequeño; el recuadro es lo que se ve:
//                             arrastrarlo o hacer clic recorre la pieza; el botón de la
//                             izquierda vuelve al inicio
//   Inicio / Fin              al principio (Tocar empieza desde ahí) / al final
//   flechas izquierda y derecha  un compás (Mayús: cuatro); RePág / AvPág: una pantalla
// Rueda: desplaza (Mayús: en el tiempo); Ctrl + rueda: zoom.

export const COLORES = ["#2B4C9B", "#8C2F39", "#5F6E1F", "#1F7373", "#6A3D7C", "#A86F12"];
const NOMBRES = ["do", "do#", "re", "re#", "mi", "fa", "fa#", "sol", "sol#", "la", "la#", "si"];
const NEGRAS = new Set([1, 3, 6, 8, 10]);

const TECLADO = 58;            // ancho del teclado, px
const REGLA = 26;              // alto de la regla, px
const FILA = 13;               // alto de una altura, px
const ALTA = 127;              // sol9
const BAJA = 12;               // do0: Compás no escribe notas más graves
const REJILLA = 120;           // semicorchea
const BORDE = 6;               // px del borde derecho que sirve para alargar
const RECORRIDO = 30;          // alto de la barra de recorrido, px

const PAPEL = "#E6EAE1";
const PAPEL_OSCURO = "#DCE1D5";
const PAPEL_CLARO = "#F5F7F2";
const TINTA = "#1F2A44";
const PAUTA = "#B9C2B3";
const ERROR = "#C8323F";
const SUENA = "#A86F12";

export function nombreAltura(altura) {
  return `${NOMBRES[altura % 12]}${Math.floor(altura / 12) - 1}`;
}

function redondear(t) { return Math.round(t / REJILLA) * REJILLA; }

export class PianoRoll {
  constructor(caja, lienzo, eventos) {
    this.caja = caja;
    this.lienzo = lienzo;
    this.g = lienzo.getContext("2d");
    this.eventos = eventos;

    this.pieza = { config: { compas: [4, 4], ppq: 480 }, pistas: [] };
    this.pistaElegida = 0;
    this.seleccion = null;         // la nota elegida (objeto de la pieza)
    this.grupo = new Set();        // notas resaltadas junto con ella (desde el código)
    this.figura = 480;
    this.escala = 0.1;             // px por tick (negra = 48 px)
    this.x0 = 0;                   // desplazamiento horizontal, px
    this.y0 = 0;                   // desplazamiento vertical, px
    this.cursor = 0;               // tick desde donde se toca
    this.cabeza = null;            // tick que suena ahora (o null)
    this.sonando = new Set();
    this.conError = new Set();
    this.compasesMal = new Set();
    this.arrastre = null;
    this.centrado = false;

    new ResizeObserver(() => this.ajustar()).observe(caja);
    lienzo.addEventListener("pointerdown", (e) => this.presionar(e));
    lienzo.addEventListener("pointermove", (e) => this.mover(e));
    lienzo.addEventListener("pointerup", (e) => this.soltar(e));
    lienzo.addEventListener("pointercancel", (e) => this.soltar(e));
    lienzo.addEventListener("dblclick", (e) => this.dobleClic(e));
    lienzo.addEventListener("wheel", (e) => this.rueda(e), { passive: false });
    caja.addEventListener("keydown", (e) => this.teclas(e));
  }

  // ───────── Datos ─────────

  poner(pieza) {
    const antes = this.seleccion && this.pistaDe(this.seleccion);
    const elegida = this.pieza.pistas[this.pistaElegida]?.nombre;
    this.pieza = pieza;
    // Conservar la pista y la nota elegidas si siguen existiendo.
    const i = pieza.pistas.findIndex((p) => p.nombre === elegida);
    this.pistaElegida = i >= 0 ? i : Math.min(this.pistaElegida, Math.max(0, pieza.pistas.length - 1));
    this.seleccion = null;
    this.grupo = new Set();
    if (antes) {
      const pista = pieza.pistas.find((p) => p.nombre === antes.pista.nombre);
      this.seleccion = pista?.notas.find((n) => n.inicio === antes.nota.inicio &&
        n.altura === antes.nota.altura && n.duracion === antes.nota.duracion) || null;
    }
    if (!this.centrado && this.notas().length) { this.centrar(); this.centrado = true; }
    this.dibujar();
  }

  notas() { return this.pieza.pistas.flatMap((p) => p.notas); }

  pistaDe(nota) {
    for (const pista of this.pieza.pistas) if (pista.notas.includes(nota)) return { pista, nota };
    return null;
  }

  elegirPista(i) { this.pistaElegida = i; this.dibujar(); }

  // Desde el código: el cursor sobre una nota la elige; sobre un uso de patrón, una
  // transformación, un `repetir` o un crescendo, elige la primera nota que produce y
  // resalta las demás, que llegan en `grupo`.
  elegirNota(nota, desplazar = true, grupo = null) {
    this.seleccion = nota;
    this.grupo = new Set(grupo || []);
    if (nota) {
      const p = this.pieza.pistas.findIndex((pista) => pista.notas.includes(nota));
      if (p >= 0 && p !== this.pistaElegida) { this.pistaElegida = p; this.eventos.alElegirPista?.(p); }
      if (desplazar) this.mostrar(nota);
    }
    this.dibujar();
  }

  marcar(conError, compasesMal) { this.conError = conError; this.compasesMal = compasesMal; this.dibujar(); }

  ponerSonando(notas, cabeza) {
    this.sonando = notas;
    this.cabeza = cabeza;
    if (cabeza !== null) this.seguir(cabeza);
    this.dibujar();
  }

  get ticksCompas() {
    const [num, den] = this.pieza.config.compas || [4, 4];
    return num * 480 * 4 / den;
  }

  get fin() {
    return Math.max(0, ...this.pieza.pistas.map((p) => p.duracion || 0), ...this.notas().map((n) => n.inicio + n.duracion));
  }

  // ───────── Geometría ─────────

  get ancho() { return this.caja.clientWidth; }
  get alto() { return this.caja.clientHeight; }
  get papel() { return this.alto - RECORRIDO; }      // borde de abajo del papel
  x(t) { return TECLADO + t * this.escala - this.x0; }
  t(x) { return (x - TECLADO + this.x0) / this.escala; }
  y(a) { return REGLA + (ALTA - a) * FILA - this.y0; }
  a(y) { return ALTA - Math.floor((y - REGLA + this.y0) / FILA); }

  limitar() {
    const maxY = Math.max(0, (ALTA - BAJA + 1) * FILA - (this.papel - REGLA));
    this.y0 = Math.min(Math.max(0, this.y0), maxY);
    // Se puede ir hasta dos compases después del final (para seguir escribiendo).
    const maxX = Math.max(0, (this.fin + 2 * this.ticksCompas) * this.escala - (this.ancho - TECLADO));
    this.x0 = Math.min(Math.max(0, this.x0), maxX);
  }

  centrar() {
    const notas = this.notas();
    const media = notas.length ? notas.reduce((s, n) => s + n.altura, 0) / notas.length : 60;
    this.y0 = (ALTA - media) * FILA - (this.papel - REGLA) / 2;
    this.x0 = 0;
    this.limitar();
  }

  mostrar(nota) {
    const x = this.x(nota.inicio), y = this.y(nota.altura);
    if (x < TECLADO || x > this.ancho - 40) this.x0 = Math.max(0, nota.inicio * this.escala - 80);
    if (y < REGLA || y > this.papel - FILA) this.y0 = (ALTA - nota.altura) * FILA - (this.papel - REGLA) / 2;
    this.limitar();
  }

  seguir(tick) {
    const x = this.x(tick);
    if (x > this.ancho - 60 || x < TECLADO) this.x0 = Math.max(0, tick * this.escala - 80);
  }

  /** Muestra el tick `tick` cerca del borde izquierdo. */
  irA(tick) {
    this.x0 = tick * this.escala - 80;
    this.limitar();
    this.dibujar();
  }

  irAlInicio() {
    this.cursor = 0;
    this.eventos.alCursor?.(0);
    this.irA(0);
  }

  irAlFinal() {
    this.x0 = this.fin * this.escala - (this.ancho - TECLADO) + 80;
    this.limitar();
    this.dibujar();
  }

  desplazar(px) {
    this.x0 += px;
    this.limitar();
    this.dibujar();
  }

  zoom(factor, xAncla = TECLADO + (this.ancho - TECLADO) / 2) {
    const tAncla = this.t(xAncla);
    this.escala = Math.min(0.6, Math.max(0.015, this.escala * factor));
    this.x0 = tAncla * this.escala - (xAncla - TECLADO);
    this.limitar();
    this.dibujar();
  }

  ajustar() {
    const dpr = window.devicePixelRatio || 1;
    this.lienzo.width = Math.round(this.ancho * dpr);
    this.lienzo.height = Math.round(this.alto * dpr);
    this.g.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (!this.centrado && this.alto > 0) this.centrar();
    this.limitar();
    this.dibujar();
  }

  // ───────── Dibujo ─────────

  dibujar() {
    if (this.pendiente) return;
    this.pendiente = requestAnimationFrame(() => { this.pendiente = null; this.pintar(); });
  }

  pintar() {
    const g = this.g, W = this.ancho, H = this.papel;
    if (!W || H <= REGLA) return;
    g.clearRect(0, 0, W, H);
    g.fillStyle = PAPEL;
    g.fillRect(0, 0, W, H);

    const aMax = Math.min(ALTA, this.a(REGLA)), aMin = Math.max(BAJA, this.a(H));

    // Filas: las de teclas negras un poco más oscuras; línea bajo cada do.
    for (let a = aMin; a <= aMax; a++) {
      const y = this.y(a);
      if (NEGRAS.has(a % 12)) { g.fillStyle = PAPEL_OSCURO; g.fillRect(TECLADO, y, W, FILA); }
      if (a % 12 === 0) { g.fillStyle = PAUTA; g.fillRect(TECLADO, y + FILA - 1, W, 1); }
    }

    // Después del final de la pieza, el papel sin pautar.
    const xFin = this.x(this.fin);
    if (xFin < W) { g.fillStyle = "rgba(31, 42, 68, 0.05)"; g.fillRect(Math.max(TECLADO, xFin), REGLA, W, H); }

    // Compases con errores, sombreados.
    const compas = this.ticksCompas;
    g.fillStyle = "rgba(200, 50, 63, 0.12)";
    for (const c of this.compasesMal) {
      const xa = this.x((c - 1) * compas), xb = this.x(c * compas);
      if (xb > TECLADO && xa < W) g.fillRect(Math.max(TECLADO, xa), REGLA, xb - Math.max(TECLADO, xa), H);
    }

    // Líneas verticales: semicorcheas (si caben), tiempos y barras.
    const tiempo = compas / (this.pieza.config.compas?.[0] || 4);
    const paso = REJILLA * this.escala >= 7 ? REJILLA : (tiempo * this.escala >= 7 ? tiempo : compas);
    const tIni = Math.floor(this.t(TECLADO) / paso) * paso;
    for (let t = Math.max(0, tIni); this.x(t) < W; t += paso) {
      const x = Math.round(this.x(t)) + 0.5;
      if (x < TECLADO) continue;
      g.strokeStyle = t % compas === 0 ? "rgba(31, 42, 68, 0.42)" : t % tiempo === 0 ? PAUTA : "rgba(185, 194, 179, 0.45)";
      g.beginPath(); g.moveTo(x, REGLA); g.lineTo(x, H); g.stroke();
    }

    // Notas: primero las de las otras pistas (tenues), al final la pista elegida.
    const orden = this.pieza.pistas.map((_, i) => i).filter((i) => i !== this.pistaElegida);
    if (this.pieza.pistas[this.pistaElegida]) orden.push(this.pistaElegida);
    for (const i of orden) {
      const pista = this.pieza.pistas[i];
      for (const n of pista.notas) this.pintarNota(n, COLORES[i % COLORES.length], i === this.pistaElegida);
    }

    this.pintarTeclado(aMin, aMax);
    this.pintarRegla(compas);
    this.pintarRecorrido();

    // Cabeza de reproducción.
    if (this.cabeza !== null) {
      const x = Math.round(this.x(this.cabeza)) + 0.5;
      if (x >= TECLADO) {
        g.strokeStyle = SUENA; g.lineWidth = 2;
        g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke();
        g.lineWidth = 1;
      }
    }

    if (!this.notas().length) {
      g.fillStyle = "rgba(31, 42, 68, 0.55)";
      g.font = "15px system-ui, sans-serif";
      g.textAlign = "center";
      g.fillText("Haz clic en el papel para poner una nota, o escribe código a la izquierda.",
                 TECLADO + (W - TECLADO) / 2, REGLA + (H - REGLA) / 2);
      g.textAlign = "start";
    }
  }

  pintarNota(n, color, elegida) {
    const g = this.g;
    const x = this.x(n.inicio), y = this.y(n.altura) + 1;
    const w = Math.max(3, n.duracion * this.escala - 1), h = FILA - 2;
    if (x + w < TECLADO || x > this.ancho || y + h < REGLA || y > this.papel) return;
    const r = Math.min(4, h / 2, w / 2);

    g.globalAlpha = elegida ? 0.45 + 0.55 * ((n.velocidad ?? 80) / 127) : 0.3;
    g.fillStyle = color;
    g.beginPath(); g.roundRect(x, y, w, h, r); g.fill();
    // Borde de la perforación: sombra abajo y luz arriba.
    if (elegida) {
      g.globalAlpha = 0.35;
      g.fillStyle = "#000"; g.fillRect(x + r, y + h - 1.5, w - 2 * r, 1.5);
      g.fillStyle = "#fff"; g.fillRect(x + r, y + 0.5, w - 2 * r, 1);
    }
    g.globalAlpha = 1;

    if (this.sonando.has(n)) {
      g.fillStyle = "rgba(255, 244, 214, 0.55)";
      g.beginPath(); g.roundRect(x, y, w, h, r); g.fill();
      g.strokeStyle = SUENA; g.lineWidth = 2;
      g.beginPath(); g.roundRect(x, y, w, h, r); g.stroke();
    }
    if (this.conError.has(n)) {
      g.strokeStyle = ERROR; g.lineWidth = 2;
      g.beginPath(); g.roundRect(x - 1, y - 1, w + 2, h + 2, r); g.stroke();
    }
    if (n.origen?.transformada && elegida) {
      g.setLineDash([3, 2]); g.strokeStyle = TINTA; g.lineWidth = 1;
      g.beginPath(); g.roundRect(x + 0.5, y + 0.5, w - 1, h - 1, r); g.stroke();
      g.setLineDash([]);
    }
    // El grupo solo se ve mientras haya una nota elegida (Escape lo quita también).
    if (this.seleccion && this.grupo.has(n) && n !== this.seleccion) {
      g.strokeStyle = TINTA; g.lineWidth = 1.5;
      g.beginPath(); g.roundRect(x - 1, y - 1, w + 2, h + 2, r + 1); g.stroke();
    }
    if (n === this.seleccion) {
      g.strokeStyle = TINTA; g.lineWidth = 2;
      g.beginPath(); g.roundRect(x - 1.5, y - 1.5, w + 3, h + 3, r + 1); g.stroke();
      g.fillStyle = TINTA; g.fillRect(x + w - 3, y + 2, 2, h - 4);   // agarradera para alargar
    }
    g.lineWidth = 1;
  }

  pintarTeclado(aMin, aMax) {
    const g = this.g;
    g.fillStyle = PAPEL_CLARO;
    g.fillRect(0, REGLA, TECLADO, this.papel - REGLA);
    g.font = "10px ui-monospace, monospace";
    g.textBaseline = "middle";
    for (let a = aMin; a <= aMax; a++) {
      const y = this.y(a);
      if (NEGRAS.has(a % 12)) {
        g.fillStyle = TINTA;
        g.fillRect(0, y + 1, TECLADO * 0.6, FILA - 2);
      } else if (a % 12 === 0 || a % 12 === 5) {
        g.fillStyle = PAUTA; g.fillRect(0, y + FILA - 0.5, TECLADO, 0.5);
      }
      if (a % 12 === 0) { g.fillStyle = TINTA; g.fillText(nombreAltura(a), TECLADO - 30, y + FILA / 2); }
    }
    g.fillStyle = PAUTA;
    g.fillRect(TECLADO - 1, REGLA, 1, this.papel - REGLA);
    g.textBaseline = "alphabetic";
  }

  pintarRegla(compas) {
    const g = this.g, W = this.ancho;
    g.fillStyle = PAPEL_CLARO;
    g.fillRect(0, 0, W, REGLA);
    g.fillStyle = PAUTA;
    g.fillRect(0, REGLA - 1, W, 1);
    g.font = "11px ui-monospace, monospace";
    g.fillStyle = TINTA;
    const cada = Math.max(1, Math.ceil(36 / (compas * this.escala)));   // números que caben
    const primero = Math.max(0, Math.floor(this.t(TECLADO) / compas));
    for (let c = primero; this.x(c * compas) < W; c++) {
      const x = this.x(c * compas);
      if (x < TECLADO - 1) continue;
      g.fillRect(Math.round(x), REGLA - 8, 1, 7);
      if (c % cada === 0) g.fillText(String(c + 1), x + 4, REGLA - 9);
    }
    // Punto desde donde se toca.
    const xc = this.x(this.cursor);
    if (xc >= TECLADO) {
      g.fillStyle = SUENA;
      g.beginPath(); g.moveTo(xc - 6, 2); g.lineTo(xc + 6, 2); g.lineTo(xc, 12); g.closePath(); g.fill();
    }
    g.fillStyle = PAPEL_CLARO;
    g.fillRect(0, 0, TECLADO - 1, REGLA - 1);
  }

  /** Barra de recorrido: escala y posición de toda la pieza a lo ancho. */
  geometriaRecorrido() {
    const izq = TECLADO + 6, ancho = Math.max(1, this.ancho - izq - 8);
    const total = Math.max(this.fin + this.ticksCompas, this.t(this.ancho), this.ticksCompas);
    return { izq, ancho, total, esc: ancho / total, arriba: this.papel };
  }

  pintarRecorrido() {
    const g = this.g, W = this.ancho;
    const { izq, esc, arriba } = this.geometriaRecorrido();
    g.fillStyle = PAPEL_CLARO;
    g.fillRect(0, arriba, W, RECORRIDO);
    g.fillStyle = PAUTA;
    g.fillRect(0, arriba, W, 1);
    g.fillRect(TECLADO - 1, arriba, 1, RECORRIDO);

    // Botón "al inicio": una barra y un triángulo hacia la izquierda.
    const cx = TECLADO / 2, cy = arriba + RECORRIDO / 2;
    g.fillStyle = TINTA;
    g.fillRect(cx - 8, cy - 6, 2, 12);
    g.beginPath(); g.moveTo(cx - 5, cy); g.lineTo(cx + 6, cy - 6); g.lineTo(cx + 6, cy + 6); g.closePath(); g.fill();

    // La pieza entera en pequeño.
    const notas = this.notas();
    if (notas.length) {
      const alturas = notas.map((n) => n.altura);
      const baja = Math.min(...alturas), alta = Math.max(...alturas);
      const fila = (RECORRIDO - 10) / Math.max(1, alta - baja + 1);
      this.pieza.pistas.forEach((pista, i) => {
        g.fillStyle = COLORES[i % COLORES.length];
        g.globalAlpha = i === this.pistaElegida ? 0.9 : 0.45;
        for (const n of pista.notas) {
          g.fillRect(izq + n.inicio * esc, arriba + 5 + (alta - n.altura) * fila,
                     Math.max(1, n.duracion * esc - 0.5), Math.max(1.5, fila));
        }
      });
      g.globalAlpha = 1;
    }

    // Lo que se ve ahora.
    const a = izq + Math.max(0, this.t(TECLADO)) * esc, b = izq + this.t(W) * esc;
    g.fillStyle = "rgba(43, 76, 155, 0.10)";
    g.fillRect(a, arriba + 2, Math.max(4, b - a), RECORRIDO - 4);
    g.strokeStyle = TINTA; g.lineWidth = 1.5;
    g.strokeRect(a + 0.75, arriba + 2.75, Math.max(4, b - a) - 1.5, RECORRIDO - 5.5);
    g.lineWidth = 1;

    // Desde dónde se toca y lo que está sonando.
    g.fillStyle = SUENA;
    const xc = izq + this.cursor * esc;
    g.beginPath(); g.moveTo(xc - 4, arriba + 1); g.lineTo(xc + 4, arriba + 1); g.lineTo(xc, arriba + 7); g.closePath(); g.fill();
    if (this.cabeza !== null) g.fillRect(izq + this.cabeza * esc - 1, arriba + 1, 2, RECORRIDO - 2);
  }

  /** Tick bajo la x de la barra de recorrido. */
  tickRecorrido(x) {
    const { izq, esc } = this.geometriaRecorrido();
    return Math.max(0, (x - izq) / esc);
  }

  // ───────── Ratón y teclado ─────────

  punto(e) {
    const r = this.lienzo.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  }

  buscar(x, y) {
    const a = this.a(y), t = this.t(x);
    const orden = [this.pistaElegida, ...this.pieza.pistas.map((_, i) => i).filter((i) => i !== this.pistaElegida)];
    for (const i of orden) {
      const pista = this.pieza.pistas[i];
      if (!pista) continue;
      for (let k = pista.notas.length - 1; k >= 0; k--) {
        const n = pista.notas[k];
        if (n.altura === a && t >= n.inicio && t < n.inicio + n.duracion + BORDE / this.escala) return n;
      }
    }
    return null;
  }

  presionar(e) {
    if (e.button !== 0) return;
    this.caja.focus({ preventScroll: true });
    const { x, y } = this.punto(e);
    if (y >= this.papel) {
      if (x < TECLADO) { this.irAlInicio(); return; }
      // Arrastrar el recuadro, o centrarlo donde se hizo clic y seguir arrastrando.
      const t = this.tickRecorrido(x), visible = this.t(this.ancho) - this.t(TECLADO);
      const inicio = Math.max(0, this.t(TECLADO));
      const dentro = t >= inicio && t <= inicio + visible;
      const desfase = dentro ? t - inicio : visible / 2;
      if (!dentro) { this.x0 = (t - desfase) * this.escala; this.limitar(); this.dibujar(); }
      this.lienzo.setPointerCapture(e.pointerId);
      this.arrastre = { modo: "recorrido", desfase };
      return;
    }
    if (y < REGLA) {
      if (x >= TECLADO) {
        this.cursor = Math.max(0, redondear(this.t(x)));
        this.eventos.alCursor?.(this.cursor);
        this.dibujar();
      }
      return;
    }
    const a = this.a(y);
    if (x < TECLADO) {
      if (a >= BAJA && a <= ALTA) this.eventos.alEscuchar?.(a, this.pieza.pistas[this.pistaElegida]?.instrumento);
      return;
    }
    if (a < BAJA || a > ALTA) return;
    const nota = this.buscar(x, y);
    this.grupo = new Set();
    this.lienzo.setPointerCapture(e.pointerId);
    if (nota) {
      this.elegirNota(nota, false);
      const xFin = this.x(nota.inicio + nota.duracion);
      const modo = x > xFin - BORDE && nota.duracion * this.escala > 10 ? "alargar" : "mover";
      this.arrastre = { modo, nota, antes: { ...nota }, desfase: this.t(x) - nota.inicio, x0: x };
      this.eventos.alElegirNota?.(nota);
      return;
    }
    const pista = this.eventos.alNecesitarPista?.() ?? this.pieza.pistas[this.pistaElegida];
    if (!pista) return;
    // La nota nueva toma la velocidad de la nota anterior de su pista (la dinámica que
    // rige ahí), para que el código no se llene de @n.
    const inicio = Math.max(0, Math.floor(this.t(x) / REJILLA) * REJILLA);
    const anterior = pista.notas.filter((n) => n.inicio <= inicio)
      .reduce((mejor, n) => (!mejor || n.inicio > mejor.inicio ? n : mejor), null);
    const nueva = { inicio, duracion: this.figura, altura: a, velocidad: anterior?.velocidad ?? 80 };
    pista.notas.push(nueva);
    this.seleccion = nueva;
    this.arrastre = { modo: "nueva", nota: nueva, antes: null, desfase: 0, x0: x };
    this.eventos.alEscuchar?.(a, pista.instrumento);
    this.dibujar();
  }

  mover(e) {
    const { x, y } = this.punto(e);
    const d = this.arrastre;
    if (!d) {
      if (y >= this.papel) { this.lienzo.style.cursor = x < TECLADO ? "pointer" : "grab"; return; }
      const n = y > REGLA && x > TECLADO ? this.buscar(x, y) : null;
      const borde = n && x > this.x(n.inicio + n.duracion) - BORDE && n.duracion * this.escala > 10;
      this.lienzo.style.cursor = y < REGLA ? "pointer" : borde ? "ew-resize" : n ? "grab" : x < TECLADO ? "pointer" : "crosshair";
      return;
    }
    if (d.modo === "recorrido") {
      this.x0 = (this.tickRecorrido(x) - d.desfase) * this.escala;
      this.limitar();
      this.lienzo.style.cursor = "grabbing";
      this.dibujar();
      return;
    }
    const n = d.nota;
    if (d.modo === "mover") {
      n.inicio = Math.max(0, redondear(this.t(x) - d.desfase));
      const a = Math.min(ALTA, Math.max(BAJA, this.a(y)));
      if (a !== n.altura) {
        n.altura = a;
        this.eventos.alEscuchar?.(a, this.pistaDe(n)?.pista.instrumento);
      }
      this.lienzo.style.cursor = "grabbing";
    } else if (d.modo === "alargar" || (d.modo === "nueva" && Math.abs(x - d.x0) > 4)) {
      n.duracion = Math.max(REJILLA, redondear(this.t(x)) - n.inicio);
    }
    this.dibujar();
  }

  soltar(e) {
    const d = this.arrastre;
    this.arrastre = null;
    if (!d) return;
    if (this.lienzo.hasPointerCapture?.(e.pointerId)) this.lienzo.releasePointerCapture(e.pointerId);
    if (d.modo === "recorrido") return;
    const n = d.nota;
    if (d.modo === "nueva") {
      this.eventos.alEditar?.({ tipo: "nueva", nota: n });
      return;
    }
    const a = d.antes;
    if (n.inicio === a.inicio && n.duracion === a.duracion && n.altura === a.altura) return;
    const soloAltura = n.inicio === a.inicio && n.duracion === a.duracion;
    this.eventos.alEditar?.({ tipo: soloAltura ? "altura" : "tiempo", nota: n, antes: a });
  }

  dobleClic(e) {
    const { x, y } = this.punto(e);
    const n = y > REGLA && y < this.papel && x > TECLADO ? this.buscar(x, y) : null;
    if (n) this.borrar(n);
  }

  borrar(n) {
    const donde = this.pistaDe(n);
    if (!donde) return;
    donde.pista.notas.splice(donde.pista.notas.indexOf(n), 1);
    if (this.seleccion === n) this.seleccion = null;
    this.dibujar();
    this.eventos.alEditar?.({ tipo: "borrar", nota: n });
  }

  rueda(e) {
    e.preventDefault();
    if (e.ctrlKey || e.metaKey) {
      this.zoom(e.deltaY < 0 ? 1.15 : 1 / 1.15, this.punto(e).x);
      return;
    }
    // Sobre la barra de recorrido, la rueda siempre recorre en el tiempo.
    const horizontal = e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) ||
      this.punto(e).y >= this.papel;
    const delta = horizontal ? (e.deltaX || e.deltaY) : e.deltaY;
    if (horizontal) this.x0 += delta; else this.y0 += delta;
    this.limitar();
    this.dibujar();
  }

  teclas(e) {
    const n = this.seleccion;
    if (e.key === "Escape") { this.seleccion = null; this.dibujar(); return; }
    const pantalla = this.ancho - TECLADO - 40;
    const navegar = {
      Home: () => this.irAlInicio(),
      End: () => this.irAlFinal(),
      ArrowLeft: () => this.desplazar(-this.ticksCompas * this.escala * (e.shiftKey ? 4 : 1)),
      ArrowRight: () => this.desplazar(this.ticksCompas * this.escala * (e.shiftKey ? 4 : 1)),
      PageUp: () => this.desplazar(-pantalla),
      PageDown: () => this.desplazar(pantalla),
    }[e.key];
    if (navegar) { e.preventDefault(); navegar(); return; }
    if (!n) return;
    if (e.key === "Delete" || e.key === "Backspace") {
      e.preventDefault();
      this.borrar(n);
    } else if (e.key === "ArrowUp" || e.key === "ArrowDown") {
      e.preventDefault();
      const antes = { ...n };
      const paso = (e.key === "ArrowUp" ? 1 : -1) * (e.shiftKey ? 12 : 1);
      n.altura = Math.min(ALTA, Math.max(BAJA, n.altura + paso));
      if (n.altura === antes.altura) return;
      this.mostrar(n);
      this.dibujar();
      this.eventos.alEscuchar?.(n.altura, this.pistaDe(n)?.pista.instrumento);
      this.eventos.alEditar?.({ tipo: "altura", nota: n, antes });
    }
  }
}
