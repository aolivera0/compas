// Editor de código: un <textarea> con el texto transparente sobre dos capas con la
// misma métrica: #resaltado (colores de sintaxis) y #marcas (diagnósticos subrayados,
// nota que suena, nota elegida en el rollo).

const CLAVES = [
  "título", "titulo", "autor", "tempo", "compás", "compas", "tonalidad", "mayor", "menor",
  "patrón", "patron", "pista", "repetir", "dinámica", "dinamica", "crescendo", "diminuendo",
  "transponer", "retrogradar", "invertir", "aumentar", "disminuir", "silencio",
];
const NO_LETRA = "(?<![\\p{L}\\d_])";
const FIN = "(?![\\p{L}\\d_])";

// Cada alternativa es un grupo; el número de grupo dice la clase.
const TOKENS = new RegExp([
  "(//[^\\n]*|/\\*[\\s\\S]*?\\*/)",                                  // 1 comentario
  '("[^"\\n]*")',                                                    // 2 cadena
  `${NO_LETRA}(${CLAVES.join("|")})${FIN}`,                          // 3 palabra clave
  `${NO_LETRA}((?:do|re|mi|fa|sol|la|si)[#b]?\\d)${FIN}`,            // 4 nota
  `([:~](?:redonda|blanca|negra|corchea|semicorchea)\\.?)`,          // 5 figura
  `${NO_LETRA}(ppp|pp|p|mp|mf|f|ff|fff)${FIN}`,                      // 6 dinámica
  "(@\\d+|[>^])",                                                    // 7 acento o velocidad
  "(\\|)",                                                           // 8 barra
  `${NO_LETRA}(\\d+)${FIN}`,                                         // 9 número
].join("|"), "gu");

const CLASES = [null, "t-coment", "t-cadena", "t-clave", "t-nota", "t-figura", "t-dinam",
                "t-acento", "t-barra", "t-num"];

function escapar(texto) {
  return texto.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
}

export function resaltar(texto) {
  let html = "";
  let ultimo = 0;
  for (const m of texto.matchAll(TOKENS)) {
    const grupo = m.findIndex((g, i) => i > 0 && g !== undefined);
    html += escapar(texto.slice(ultimo, m.index));
    html += `<span class="${CLASES[grupo]}">${escapar(m[0])}</span>`;
    ultimo = m.index + m[0].length;
  }
  return html + escapar(texto.slice(ultimo));
}

export class Editor {
  constructor({ texto, resaltado, marcas, alCambiar, alMoverCursor }) {
    this.area = texto;
    this.capaResaltado = resaltado;
    this.capaMarcas = marcas;
    this.alCambiar = alCambiar;
    this.rangos = [];                      // [{inicio, fin, clase}] en índices del texto

    texto.addEventListener("input", () => {
      this.pintar();
      this.alCambiar(this.valor);
    });
    texto.addEventListener("scroll", () => this.sincronizarScroll());
    texto.addEventListener("keydown", (e) => this.teclas(e));
    const avisarCursor = () => {
      const { linea, columna } = this.posicion(texto.selectionStart);
      alMoverCursor?.(linea, columna);
    };
    texto.addEventListener("click", avisarCursor);
    texto.addEventListener("keyup", (e) => {
      if (e.key.startsWith("Arrow") || e.key === "Home" || e.key === "End") avisarCursor();
    });
  }

  get valor() { return this.area.value; }

  /** Reemplaza todo el texto (al cargar un ejemplo, importar o regenerar). */
  poner(texto) {
    this.area.value = texto;
    this.area.setSelectionRange(0, 0);
    this.area.scrollTop = 0;
    this.pintar();
  }

  /** Índice en el texto de (línea, columna), ambas desde 1. */
  indice(linea, columna) {
    let i = 0;
    for (let l = 1; l < linea; l++) {
      const salto = this.area.value.indexOf("\n", i);
      if (salto < 0) return this.area.value.length;
      i = salto + 1;
    }
    return Math.min(i + columna - 1, this.area.value.length);
  }

  posicion(indice) {
    const antes = this.area.value.slice(0, indice);
    const linea = antes.split("\n").length;
    return { linea, columna: indice - antes.lastIndexOf("\n") };
  }

  fragmento(linea, columna, longitud) {
    const i = this.indice(linea, columna);
    return this.area.value.slice(i, i + longitud);
  }

  /** Cambia un fragmento sin tocar el resto (edición desde el rollo). */
  reemplazar(linea, columna, longitud, nuevo) {
    const i = this.indice(linea, columna);
    const { selectionStart, selectionEnd, scrollTop, scrollLeft } = this.area;
    this.area.value = this.area.value.slice(0, i) + nuevo + this.area.value.slice(i + longitud);
    const delta = nuevo.length - longitud;
    const mover = (p) => (p > i ? p + delta : p);
    this.area.setSelectionRange(mover(selectionStart), mover(selectionEnd));
    this.area.scrollTop = scrollTop;
    this.area.scrollLeft = scrollLeft;
    this.pintar();
    this.alCambiar(this.valor);
  }

  /** Lleva el cursor a un lugar y lo selecciona (al hacer clic en un mensaje). */
  ir(linea, columna, longitud = 1) {
    const i = this.indice(linea, columna);
    this.area.focus();
    this.area.setSelectionRange(i, i + longitud);
    // Centrar la línea a la vista.
    const estilo = getComputedStyle(this.area);
    const alto = parseFloat(estilo.lineHeight);
    this.area.scrollTop = Math.max(0, (linea - 1) * alto - this.area.clientHeight / 2);
    // Y a lo ancho, si la columna no se ve.
    const medida = document.createElement("canvas").getContext("2d");
    medida.font = `${estilo.fontSize} ${estilo.fontFamily}`;
    const x = (columna - 1) * medida.measureText("0").width;
    if (x < this.area.scrollLeft || x > this.area.scrollLeft + this.area.clientWidth - 60) {
      this.area.scrollLeft = Math.max(0, x - this.area.clientWidth / 2);
    }
    this.sincronizarScroll();
  }

  /** marcas: [{linea, columna, longitud, clase}] */
  marcar(marcas) {
    this.rangos = marcas
      .filter((m) => m.linea && m.columna)
      .map((m) => {
        const inicio = this.indice(m.linea, m.columna);
        const fin = m.lineaFin ? this.indice(m.lineaFin, m.columnaFin)
                               : inicio + Math.max(1, m.longitud || 1);
        return { inicio, fin, clase: m.clase };
      });
    this.pintarMarcas();
  }

  pintar() {
    // El salto y el espacio finales igualan la altura del textarea con la de las capas.
    this.capaResaltado.innerHTML = resaltar(this.area.value) + "\n ";
    this.pintarMarcas();
  }

  pintarMarcas() {
    const texto = this.area.value;
    const cortes = new Set([0, texto.length]);
    for (const r of this.rangos) { cortes.add(r.inicio); cortes.add(Math.min(r.fin, texto.length)); }
    const puntos = [...cortes].sort((a, b) => a - b);
    let html = "";
    for (let k = 0; k < puntos.length - 1; k++) {
      const [a, b] = [puntos[k], puntos[k + 1]];
      const clases = this.rangos.filter((r) => r.inicio <= a && r.fin >= b).map((r) => r.clase);
      const trozo = escapar(texto.slice(a, b));
      html += clases.length ? `<mark class="${[...new Set(clases)].join(" ")}">${trozo}</mark>` : trozo;
    }
    this.capaMarcas.innerHTML = html + "\n ";
    this.sincronizarScroll();
  }

  sincronizarScroll() {
    for (const capa of [this.capaResaltado, this.capaMarcas]) {
      capa.scrollTop = this.area.scrollTop;
      capa.scrollLeft = this.area.scrollLeft;
    }
  }

  teclas(e) {
    // Tab escribe dos espacios; después de Escape, Tab sale del editor (teclado).
    if (e.key === "Escape") { this.tabLibre = true; return; }
    if (e.key === "Tab" && this.tabLibre) { this.tabLibre = false; return; }
    this.tabLibre = false;
    if (e.key === "Tab" && !e.ctrlKey && !e.altKey && !e.metaKey) {
      e.preventDefault();
      const { selectionStart: a, selectionEnd: b } = this.area;
      this.area.setRangeText("  ", a, b, "end");
      this.pintar();
      this.alCambiar(this.valor);
    }
  }
}
