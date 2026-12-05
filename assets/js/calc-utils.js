/* ==========================================================
   Interactive Calculus — utilitários numéricos compartilhados
   Depende de math.js (global `math`).
   ========================================================== */
(function (global) {
  'use strict';

  /**
   * Normaliza a notação usada em aulas no Brasil para a sintaxe do math.js:
   *   sen -> sin, tg -> tan, cotg -> cot, ln -> log, arcsen -> asin, ...
   * Também aceita vírgula decimal ("0,5") quando não há ambiguidade com argumentos.
   */
  function normalizeExpr(text) {
    if (typeof text !== 'string') throw new Error('Expressão vazia.');
    let s = text.trim();
    if (!s) throw new Error('Expressão vazia.');
    const map = [
      [/\barcsen\b/g, 'asin'], [/\barccos\b/g, 'acos'], [/\barctg\b/g, 'atan'], [/\barctan\b/g, 'atan'],
      [/\bsenh\b/g, 'sinh'], [/\btgh\b/g, 'tanh'],
      [/\bsen\b/g, 'sin'], [/\bcotg\b/g, 'cot'], [/\btg\b/g, 'tan'], [/\bln\b/g, 'log'],
      [/π/g, 'pi'], [/·/g, '*'], [/−/g, '-']
    ];
    for (const [re, rep] of map) s = s.replace(re, rep);
    return s;
  }

  /** Converte o resultado do math.js em número real (ou NaN). */
  function toReal(v) {
    if (typeof v === 'number') return v;
    if (v && typeof v === 'object') {
      if (v.isComplex) return Math.abs(v.im) < 1e-12 ? v.re : NaN;
      if (v.isBigNumber || v.isFraction) return Number(v);
      if (typeof v.valueOf === 'function') {
        const n = Number(v.valueOf());
        if (!Number.isNaN(n)) return n;
      }
    }
    return NaN;
  }

  /**
   * Compila uma expressão e devolve { node, fn } onde fn(scope) -> número real.
   * Lança erro com mensagem amigável se a sintaxe for inválida ou se usar
   * variáveis não permitidas.
   */
  function compile(text, allowedVars) {
    const src = normalizeExpr(text);
    let node;
    try {
      node = math.parse(src);
    } catch (e) {
      throw new Error(`Não consegui interpretar "${text}": ${e.message}`);
    }
    const known = new Set(allowedVars);
    node.filter(n => n.isFunctionNode).forEach(n => {
      const name = n.fn && n.fn.name;
      if (name && typeof math[name] !== 'function') {
        throw new Error(`Função desconhecida "${name}". Exemplos válidos: sin, cos, tan, exp, log, sqrt, abs.`);
      }
    });
    node.filter(n => n.isSymbolNode).forEach(n => {
      const name = n.name;
      const isFnName = node.filter(m => m.isFunctionNode && m.fn === n).length > 0;
      if (isFnName || known.has(name)) return;
      if (name in math && typeof math[name] !== 'function') return; // pi, e, i, ...
      if (typeof math[name] === 'function') return;
      throw new Error(`Variável desconhecida "${name}". Use apenas ${allowedVars.join(', ')}.`);
    });
    const code = node.compile();
    return { node, src, fn: (scope) => toReal(code.evaluate(scope)) };
  }

  /**
   * Derivada simbólica (math.js). Se não for possível, usa diferença central.
   * Devolve fn(scope) -> número.
   */
  function derivative(compiled, variable) {
    try {
      let d = math.derivative(compiled.node, variable);
      try { d = math.simplify(d); } catch (e) { /* mantém a forma não simplificada */ }
      const code = d.compile();
      return { symbolic: true, text: d.toString(), fn: (scope) => toReal(code.evaluate(scope)) };
    } catch (e) {
      return {
        symbolic: false,
        text: '(numérica)',
        fn: (scope) => {
          const x = scope[variable];
          const h = 1e-5 * Math.max(1, Math.abs(x));
          const a = compiled.fn({ ...scope, [variable]: x + h });
          const b = compiled.fn({ ...scope, [variable]: x - h });
          return (a - b) / (2 * h);
        }
      };
    }
  }

  /** Avalia um texto numérico simples, como "2*pi" ou "-3". */
  function evalNumber(text, label) {
    let v;
    try {
      v = toReal(math.evaluate(normalizeExpr(String(text))));
    } catch (e) {
      throw new Error(`Valor inválido em ${label}: "${text}"`);
    }
    if (!Number.isFinite(v)) throw new Error(`Valor inválido em ${label}: "${text}"`);
    return v;
  }

  /** Regra de Simpson composta em [a, b] com n subintervalos (n par). */
  function simpson(f, a, b, n = 1000) {
    if (n % 2) n += 1;
    const h = (b - a) / n;
    let s = f(a) + f(b);
    for (let i = 1; i < n; i++) s += f(a + i * h) * (i % 2 ? 4 : 2);
    return (s * h) / 3;
  }

  /** Simpson 2D em [ax,bx]×[ay,by]. */
  function simpson2D(f, ax, bx, ay, by, n = 120) {
    if (n % 2) n += 1;
    const hx = (bx - ax) / n, hy = (by - ay) / n;
    const w = (i) => (i === 0 || i === n ? 1 : i % 2 ? 4 : 2);
    let s = 0;
    for (let i = 0; i <= n; i++) {
      const x = ax + i * hx;
      for (let j = 0; j <= n; j++) {
        const v = f(x, ay + j * hy);
        if (Number.isFinite(v)) s += w(i) * w(j) * v;
      }
    }
    return (s * hx * hy) / 9;
  }

  /** Formata números de forma compacta para a interface. */
  function fmt(v, digits = 4) {
    if (!Number.isFinite(v)) return Number.isNaN(v) ? 'indefinido' : (v > 0 ? '+∞' : '−∞');
    if (v === 0 || Math.abs(v) < 1e-12) return '0';
    const a = Math.abs(v);
    if (a >= 1e6 || a < 1e-4) return v.toExponential(digits - 1).replace('-', '−');
    return Number(v.toFixed(digits)).toString().replace('-', '−');
  }

  function fmtVec(arr, digits = 3) {
    return '(' + arr.map(v => fmt(v, digits)).join(', ') + ')';
  }

  /** Mapa de cores Viridis (aproximação por 6 pontos de controle). t ∈ [0, 1]. */
  const VIRIDIS = [
    [0.267, 0.005, 0.329], [0.229, 0.322, 0.546], [0.128, 0.567, 0.551],
    [0.369, 0.789, 0.383], [0.741, 0.873, 0.150], [0.993, 0.906, 0.144]
  ];
  function viridis(t) {
    t = Math.min(1, Math.max(0, Number.isFinite(t) ? t : 0));
    const p = t * (VIRIDIS.length - 1);
    const i = Math.min(VIRIDIS.length - 2, Math.floor(p));
    const f = p - i;
    const a = VIRIDIS[i], b = VIRIDIS[i + 1];
    return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
  }

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }

  function showError(el, msg) {
    el.textContent = msg;
    el.classList.add('show');
  }
  function clearError(el) {
    el.textContent = '';
    el.classList.remove('show');
  }

  global.Calc = {
    normalizeExpr, toReal, compile, derivative, evalNumber,
    simpson, simpson2D, fmt, fmtVec, viridis, escapeHtml, showError, clearError
  };
})(window);
