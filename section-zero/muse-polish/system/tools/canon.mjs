// Match the studio's canon.py for JSON values as parsed by JavaScript.
// Preserve object order. Keep tuples and individual keyframes on one line.
const scalar = v => v === null || typeof v !== 'object';
const tuple = v => Array.isArray(v) && v.every(scalar);
const inline = a => a.every(scalar) ||
  (a.some(scalar) && a.every(v => scalar(v) || tuple(v)));

function encode(v, depth) {
  if (scalar(v)) {
    if (typeof v === 'number') {
      if (!Number.isFinite(v)) throw Error('A non-finite number cannot be saved');
      if (Object.is(v, -0)) return '-0.0';
      if (Math.abs(v) < 1e-4 && v !== 0)
        return v.toExponential().replace(/e-(\d)$/, 'e-0$1');
    }
    const s = JSON.stringify(v);
    if (s === undefined) throw Error('Not a JSON value');
    return s;
  }
  const list = Array.isArray(v);
  if (list && inline(v)) return '[' + v.map(x => encode(x, depth+1)).join(', ') + ']';
  const pad = '  '.repeat(depth);
  const parts = list ? v.map(x => encode(x, depth+1))
    : Object.entries(v).map(([k,x]) => JSON.stringify(k) + ': ' + encode(x, depth+1));
  if (!parts.length) return list ? '[]' : '{}';
  const sep = '\n' + pad + '  ';
  return (list ? '[' : '{') + sep + parts.join(',' + sep) + '\n' + pad + (list ? ']' : '}');
}

export const stringify = value => encode(value, 0) + '\n';
