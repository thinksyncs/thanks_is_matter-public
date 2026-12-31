// Local baseline. Use the exact demo recognizer and demo answer function.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const read = name => fs.readFileSync(new URL(name, import.meta.url), 'utf8');
const [,first,second] = read('natural-demo.html').split('<script>');
const ctx = vm.createContext({});
const solver = second.slice(second.indexOf('function mock('),second.indexOf('function element('));
vm.runInContext(first.split('</script>')[0] + '\n' + solver, ctx, {timeout: 2000});
const data = JSON.parse(read('data/natural_cases.json'));
const counts = {};
for (const group of ['supported','uncovered']) {
  const hits = [];
  for (const [,text,answer] of data[group]) {
    const route = ctx.route(text,false);
    assert.equal(route.kind, group === 'supported' ? 'task' : 'literal');
    hits.push(ctx.mock([['user',route.body]]) === answer);
  }
  counts[group] = {exact:hits.filter(Boolean).length, total:hits.length};
}
assert.deepEqual(counts,{supported:{exact:12,total:12},uncovered:{exact:0,total:6}});
console.log(JSON.stringify(counts,null,2));
