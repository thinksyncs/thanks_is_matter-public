// Check the standalone demo against the fixtures and grammar used in Python.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const read = name => fs.readFileSync(new URL(name, import.meta.url), 'utf8');
const script = read('natural-demo.html').split('<script>')[1].split('</script>')[0];
const ctx = vm.createContext({});
vm.runInContext(script, ctx, {timeout: 2000});
const rules = JSON.parse(read('natural_rules.json'));
assert.deepEqual(JSON.parse(vm.runInContext('JSON.stringify(rules)', ctx)), rules);
const cases = JSON.parse(read('data/natural_cases.json'));
let checks = 0;
function check(text, completed, kind, body) {
  const result = ctx.route(text, completed);
  assert.equal(result.kind, kind);
  assert.equal(result.body, body);
  checks++;
}
for (const done of [false,true]) {
  for (const [body] of cases.supported) {
    for (const a of rules.prefixes) for (const b of rules.suffixes) {
      check(a+body+b, done, 'task', body);
    }
  }
  for (const x of rules.ack) check(x, done, done ? 'local' : 'literal', done ? null : x);
  for (const text of [...cases.literal,...cases.uncovered.map(x=>x[1])]) check(text, done, 'literal', text);
}
console.log('Demo route checks passed',checks);
