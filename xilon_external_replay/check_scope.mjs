/* Independent ledger membership replay. This does not apply the theorem. */
import fs from 'node:fs';
import assert from 'node:assert/strict';

function parse(line) {
  let res = [], part = '', quoted = false;
  for (let i=0;i<line.length;++i) {
    const c=line[i];
    if (c === '"') {
      if (quoted && line[i+1] === '"') { part+='"'; ++i; }
      else quoted=!quoted;
    } else if (c === ',' && !quoted) {
      res.push(part); part='';
    } else part+=c;
  }
  assert(!quoted);
  res.push(part);
  return res;
}
const [, , source, expected] = process.argv;
const [header, ...records] = fs.readFileSync(source,'utf8').trimEnd().split(/\r?\n/);
const fields = parse(header);
const graph = fields.indexOf('id'), status = fields.indexOf('statut'),
  index = fields.indexOf('index');
assert(graph>=0 && status>=0 && index>=0);
const seen = new Set(), stars = new Set(), others = new Set();
for (const line of records) {
  const row = parse(line);
  const key = row[graph], split = key.lastIndexOf(':');
  assert(!seen.has(key));
  seen.add(key);
  if (row[status] === 'EXCLUS') continue;
  assert(['NEELIMINAT','EXCLUS_CU_CLIFT'].includes(row[status]));
  const edges = JSON.parse(key.slice(0,split)), first = Number(key.slice(split+1))+1;
  assert.equal(edges.length,11);
  assert(Number.isInteger(first) && first>=1 && first<11);
  let latest = true;
  for (let j=0;j<edges.length;j++) {
    assert.equal(edges[j].length,2);
    const [a,b]=edges[j];
    assert([a,b].every(t=>Number.isInteger(t) && t>=0 && t<=j));
    if (Math.max(a,b)!==j) latest=false;
  }
  const i=Number(row[index]);assert(Number.isInteger(i));
  assert(!stars.has(i) && !others.has(i));
  (latest?stars:others).add(i);
}
const result = {
  inventory: seen.size, star_indices: [...stars].sort((a,b)=>a-b),
  other_indices: [...others].sort((a,b)=>a-b),
  star: stars.size, other: others.size, open: stars.size+others.size
};
if (expected) assert.deepEqual(result, JSON.parse(fs.readFileSync(expected,'utf8')));
console.log(JSON.stringify({inventory:result.inventory,star:result.star,other:result.other,open:result.open}));
