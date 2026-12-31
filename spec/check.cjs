// npm install --ignore-scripts @informalsystems/quint@0.35.1 antlr4ts@0.5.0-alpha.4
// node check.cjs courtesy.qnt
const fs = require('node:fs');
const get = p => require('@informalsystems/quint/dist/src/' + p);
const P = get('parsing/quintParserFrontend.js');
const { newIdGenerator } = get('idGenerator.js');
const { analyzeModules } = get('quintAnalyzer.js');
const { Evaluator } = get('runtime/impl/evaluator.js');
const { newRng } = get('rng.js');
const { newTraceRecorder } = get('runtime/trace.js');
const source = fs.readFileSync(process.argv[2] || 'courtesy.qnt', 'utf8');

function compile(text) {
  const p = P.parsePhase4toposort(P.parsePhase3importAndNameResolution(
    P.parsePhase1fromText(newIdGenerator(), text, 'courtesy.qnt')));
  if (p.errors.length) throw p.errors;
  const [errors] = analyzeModules(p.table, p.modules);
  if (errors.length) throw errors;
  return p;
}
const expression = (p, n) => p.modules[0].declarations.find(d => d.name === n).expr;
const engine = p => {
  const rng = newRng(1n);
  return new Evaluator(p.table, newTraceRecorder(0, rng), rng);
};
const value = r => { if (r.isLeft()) throw r.value; return r.value; };
const p = compile(source);
console.log('type/effect checks: OK');
console.log('test', engine(p).test(
  p.modules[0].declarations.find(d => d.name === 'controls'), 1, 0, () => {}));
for (const name of ['step', 'badPending', 'badCommit', 'badHistory']) {
  const o = engine(p).simulate(expression(p, 'init'), expression(p, name),
    expression(p, 'inv'), [], [], 1000, 20, 1);
  console.log(name, { seed: 1, status: o.status, samples: o.samples,
    errors: o.errors, stats: o.traceStatistics,
    traceLengths: o.bestTraces.map(t => t.states.length) });
}

// JS schedules every finite input; Quint evaluates all transitions and invariants.
const cases = [];
for (let f = 0; f < 4; f++) for (let t = 0; t < 8; t++)
  for (const ok of [false, true]) for (const finish of [false, true])
    for (const answer of [10, 11])
      cases.push({ f, args: [t, ok, finish, answer, f], name: 'move' + cases.length });
const extra = '\nval snapshot = { reference: reference, agent: agent, authored: authored, atomic: atomic }\n' +
  cases.map(c => 'action ' + c.name + ' = attempt(' + c.args.join(',') + ')').join('\n');
const q = compile(source.replace(/}\s*$/, extra + '\n}'));
const key = s => JSON.stringify(s, (k, v) =>
  k === 'id' ? undefined : typeof v === 'bigint' ? v.toString() : v);

function enumerate(fault, bound) {
  const e = engine(q), ex = n => expression(q, n);
  value(e.evaluate(ex('init'))); e.shift();
  if (!value(e.evaluate(ex('inv'))).value) throw Error('initial invariant');
  const root = value(e.evaluate(ex('snapshot')));
  let front = [{ state: root, path: [] }], edges = 0;
  const seen = new Set([key(root)]), levels = [1];
  for (let depth = 1; depth <= bound; depth++) {
    const next = [];
    for (const node of front) for (const c of cases.filter(c => c.f === fault)) {
      e.updateState(node.state);
      const enabled = value(e.evaluate(ex(c.name)));
      if (enabled.kind !== 'bool' || !enabled.value) throw Error('disabled action');
      e.shift(); edges++;
      const good = value(e.evaluate(ex('inv')));
      const state = value(e.evaluate(ex('snapshot')));
      const path = node.path.concat([c.args.slice(0, 4)]);
      if (!good.value) return { fault, status: 'violation', depth, edges, path };
      const k = key(state);
      if (!seen.has(k)) { seen.add(k); next.push({ state, path }); }
    }
    front = next; levels.push(front.length);
  }
  return { fault, status: 'ok', bound, edges, states: seen.size, levels };
}
for (let f = 0; f < 4; f++) console.log('enumeration', enumerate(f, 3));
