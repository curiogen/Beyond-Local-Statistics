// Small-network versions of the models used in the study, for the interactive
// illustrations. The equations follow scripts/netgeom/models.py exactly; only
// the random-number generator differs, so individual drawings are illustrations,
// not the networks analysed in the article.

// ---------------------------------------------------------------- random numbers
export function rng(seed) {                    // mulberry32: small, fast, seedable
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function normal(rand) {                 // Box-Muller
  return Math.sqrt(-2 * Math.log(1 - rand())) * Math.cos(2 * Math.PI * rand());
}

// ---------------------------------------------------------------- hyperbolic (PSO snapshot)
export const psoBeta = (gamma) => 1 / (gamma - 1);
export function radii(N, gamma) {
  const b = psoBeta(gamma);
  return Array.from({ length: N }, (_, i) => b * 2 * Math.log(i + 1) + (1 - b) * 2 * Math.log(N));
}
export function hypDist(r1, r2, dth) {
  const x = Math.cosh(r1) * Math.cosh(r2) - Math.sinh(r1) * Math.sinh(r2) * Math.cos(dth);
  return Math.acosh(Math.max(x, 1));
}
export const fermiDirac = (d, R, T) => 1 / (1 + Math.exp((d - R) / (2 * T)));
const angDiff = (a, b) => Math.PI - Math.abs(Math.PI - Math.abs(a - b));

export function calibrateR(N, T, k, gamma, nPairs = 20000) {
  const r = radii(N, gamma), rand = rng(1);
  const pairs = Array.from({ length: nPairs }, () => {
    const i = Math.floor(rand() * N); let j = Math.floor(rand() * (N - 1)); if (j >= i) j++;
    return hypDist(r[i], r[j], rand() * Math.PI);
  });
  let lo = 0, hi = 6 * Math.log(N) + 40;
  for (let it = 0; it < 50; it++) {
    const mid = (lo + hi) / 2;
    const kbar = (N - 1) * pairs.reduce((s, d) => s + fermiDirac(d, mid, T), 0) / nPairs;
    if (kbar < k) lo = mid; else hi = mid;
  }
  return (lo + hi) / 2;
}

export function hyperbolic({ N, T, k, gamma, seed }) {
  const rand = rng(seed), r = radii(N, gamma), R = calibrateR(N, T, k, gamma);
  const theta = Array.from({ length: N }, () => rand() * 2 * Math.PI);
  const edges = [];
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++)
    if (rand() < fermiDirac(hypDist(r[i], r[j], angDiff(theta[i], theta[j])), R, T)) edges.push([i, j]);
  return { N, edges, r, theta, R };
}

// ---------------------------------------------------------------- Waxman
export function waxman({ N, k, alpha, seed }) {
  const L = Math.SQRT2, rand = rng(seed), cal = rng(2);
  let s = 0; const n = 20000;                  // expected degree at q = 1
  for (let t = 0; t < n; t++) s += Math.exp(-Math.hypot(cal() - cal(), cal() - cal()) / (alpha * L));
  const q = Math.min(1, k / ((N - 1) * s / n));
  const xy = Array.from({ length: N }, () => [rand(), rand()]);
  const edges = [];
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const d = Math.hypot(xy[i][0] - xy[j][0], xy[i][1] - xy[j][1]);
    if (rand() < q * Math.exp(-d / (alpha * L))) edges.push([i, j]);
  }
  return { N, edges, xy, q };
}

// ---------------------------------------------------------------- random controls
export function erdosRenyi(N, m, seed) {        // G(n, m)
  const rand = rng(seed), seen = new Set(), edges = [];
  while (edges.length < m) {
    const i = Math.floor(rand() * N), j = Math.floor(rand() * N);
    if (i === j) continue;
    const key = i < j ? i * N + j : j * N + i;
    if (!seen.has(key)) { seen.add(key); edges.push(i < j ? [i, j] : [j, i]); }
  }
  return { N, edges };
}

export function degreePreserving(N, edges0, seed, swapsPerEdge = 10) {   // double-edge swaps
  const rand = rng(seed), edges = edges0.map((e) => e.slice());
  const key = (a, b) => (a < b ? a * N + b : b * N + a);
  const seen = new Set(edges.map(([a, b]) => key(a, b)));
  const m = edges.length; let done = 0, tries = 0;
  while (done < swapsPerEdge * m && tries < 100 * swapsPerEdge * m && m > 1) {
    tries++;
    const x = Math.floor(rand() * m), y = Math.floor(rand() * m); if (x === y) continue;
    let [a, b] = edges[x], [c, d] = edges[y];
    if (rand() < 0.5) [c, d] = [d, c];
    if (a === d || c === b || a === c || b === d) continue;
    if (seen.has(key(a, d)) || seen.has(key(c, b))) continue;
    seen.delete(key(a, b)); seen.delete(key(c, d)); seen.add(key(a, d)); seen.add(key(c, b));
    edges[x] = [a, d]; edges[y] = [c, b]; done++;
  }
  return { N, edges };
}

// ---------------------------------------------------------------- simple observables
export function stats({ N, edges }) {
  const adj = Array.from({ length: N }, () => new Set());
  for (const [a, b] of edges) { adj[a].add(b); adj[b].add(a); }
  const deg = adj.map((s) => s.size);
  let tri = 0, triples = 0;
  for (let v = 0; v < N; v++) {
    const nb = [...adj[v]]; triples += (nb.length * (nb.length - 1)) / 2;
    for (let i = 0; i < nb.length; i++) for (let j = i + 1; j < nb.length; j++) if (adj[nb[i]].has(nb[j])) tri++;
  }
  // largest connected component
  const comp = new Array(N).fill(-1); let best = 0;
  for (let s = 0, c = 0; s < N; s++) {
    if (comp[s] >= 0) continue;
    let size = 0; const stack = [s]; comp[s] = c;
    while (stack.length) { const v = stack.pop(); size++; for (const u of adj[v]) if (comp[u] < 0) { comp[u] = c; stack.push(u); } }
    best = Math.max(best, size); c++;
  }
  const mean = deg.reduce((a, b) => a + b, 0) / N;
  const sd = Math.sqrt(deg.reduce((a, b) => a + (b - mean) ** 2, 0) / N);
  return { meanDegree: mean, maxDegree: Math.max(...deg), degreeCV: sd / mean,
           transitivity: triples ? tri / triples : 0, lccFraction: best / N, degree: deg };
}

// ---------------------------------------------------------------- linear algebra for the demos
export function pearson(X) {                    // X: array of rows (M x p)
  const M = X.length, p = X[0].length;
  const mu = Array(p).fill(0), sd = Array(p).fill(0);
  for (const row of X) row.forEach((v, j) => (mu[j] += v / M));
  for (const row of X) row.forEach((v, j) => (sd[j] += (v - mu[j]) ** 2 / (M - 1)));
  const s = sd.map(Math.sqrt), C = Array.from({ length: p }, () => Array(p).fill(0));
  for (let a = 0; a < p; a++) for (let b = a; b < p; b++) {
    let c = 0; for (const row of X) c += (row[a] - mu[a]) * (row[b] - mu[b]);
    C[a][b] = C[b][a] = a === b ? 1 : c / ((M - 1) * s[a] * s[b]);
  }
  return C;
}

export function eigSym(A) {                     // cyclic Jacobi; returns values (descending) and vectors (columns)
  const n = A.length, a = A.map((r) => r.slice());
  const V = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => +(i === j)));
  for (let sweep = 0; sweep < 60; sweep++) {
    let off = 0; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) off += a[i][j] ** 2;
    if (off < 1e-20) break;
    for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) {
      if (Math.abs(a[p][q]) < 1e-15) continue;
      const th = (a[q][q] - a[p][p]) / (2 * a[p][q]);
      const t = Math.sign(th || 1) / (Math.abs(th) + Math.sqrt(th * th + 1));
      const c = 1 / Math.sqrt(t * t + 1), s = t * c;
      for (let k = 0; k < n; k++) { const x = a[k][p], y = a[k][q]; a[k][p] = c * x - s * y; a[k][q] = s * x + c * y; }
      for (let k = 0; k < n; k++) { const x = a[p][k], y = a[q][k]; a[p][k] = c * x - s * y; a[q][k] = s * x + c * y; }
      for (let k = 0; k < n; k++) { const x = V[k][p], y = V[k][q]; V[k][p] = c * x - s * y; V[k][q] = s * x + c * y; }
    }
  }
  const order = [...Array(n).keys()].sort((i, j) => a[j][j] - a[i][i]);
  return { values: order.map((i) => a[i][i]), vectors: V.map((row) => order.map((i) => row[i])) };
}
