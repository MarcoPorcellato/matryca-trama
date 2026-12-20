const test = require('node:test');
const assert = require('node:assert/strict');
const { shortestPath, linkDirectionIn } = require('../../apps/synthetic_demo/web/path.js');
const graph = {nodes:['s','a','b','c','t','alone'].map(id=>({id})),edges:[
  {id:'sc',from:'s',to:'c'},{id:'cb',from:'c',to:'b'},{id:'bt',from:'b',to:'t'},
  {id:'sa',from:'s',to:'a'},{id:'at',from:'a',to:'t'}]};

test('a route minimizes link count instead of following the first longer branch',()=>{
  assert.deepEqual(shortestPath(graph,'s','t'),{status:'found',nodeIds:['s','a','t'],edgeIds:['sa','at']});
});
test('links can be traversed in either direction',()=>{
  assert.deepEqual(shortestPath(graph,'t','s'),{status:'found',nodeIds:['t','a','s'],edgeIds:['at','sa']});
});
test('equal paths use node-ID order independent of input ordering',()=>{
  const tied={nodes:[{id:'s'},{id:'b'},{id:'a'},{id:'t'}],edges:[
    {id:'sb',from:'s',to:'b'},{id:'bt',from:'b',to:'t'},
    {id:'sa',from:'s',to:'a'},{id:'at',from:'a',to:'t'}]};
  const expected={status:'found',nodeIds:['s','a','t'],edgeIds:['sa','at']};
  assert.deepEqual(shortestPath(tied,'s','t'),expected);
  assert.deepEqual(shortestPath({nodes:[...tied.nodes].reverse(),edges:[...tied.edges].reverse()},'s','t'),expected);
});
test('parallel links use edge-ID order even when their directions differ',()=>{
  const parallel={nodes:[{id:'s'},{id:'a'}],edges:[{id:'z',from:'s',to:'a'},{id:'a',from:'a',to:'s'}]};
  assert.deepEqual(shortestPath(parallel,'s','a'),{status:'found',nodeIds:['s','a'],edgeIds:['a']});
});
test('identical valid endpoints have a zero-link path',()=>{
  assert.deepEqual(shortestPath(graph,'alone','alone'),{status:'found',nodeIds:['alone'],edgeIds:[]});
});
test('disconnected valid endpoints are distinct from incomplete choices',()=>{
  assert.deepEqual(shortestPath(graph,'s','alone'),{status:'unreachable',nodeIds:[],edgeIds:[]});
  for(const [start,end]of[[null,'s'],['s',null],['unknown','t'],['s','unknown']]){
    assert.deepEqual(shortestPath(graph,start,end),{status:'incomplete',nodeIds:[],edgeIds:[]});
  }
});
test('dangling edges and cycles do not invent or repeat nodes',()=>{
  const cyclic={nodes:[{id:'a'},{id:'b'},{id:'c'}],edges:[
    {id:'outside',from:'a',to:'hidden'},{id:'aa',from:'a',to:'a'},
    {id:'ab',from:'a',to:'b'},{id:'ba',from:'b',to:'a'},{id:'bc',from:'b',to:'c'}]};
  assert.deepEqual(shortestPath(cyclic,'a','c'),{status:'found',nodeIds:['a','b','c'],edgeIds:['ab','bc']});
});
test('path projection leaves frozen input arrays and values untouched',()=>{
  const frozen=structuredClone(graph);
  frozen.nodes.forEach(Object.freeze);frozen.edges.forEach(Object.freeze);
  Object.freeze(frozen.nodes);Object.freeze(frozen.edges);Object.freeze(frozen);
  const before=JSON.stringify(frozen);
  assert.deepEqual(shortestPath(frozen,'s','t'),{status:'found',nodeIds:['s','a','t'],edgeIds:['sa','at']});
  assert.equal(JSON.stringify(frozen),before);
});

test('direction survives reversed travel and excludes hidden endpoints', () => {
  const view = {nodes:['a','b','c'].map(id => ({id})), edges:[
    {id:'1',from:'a',to:'b'}, {id:'2',from:'a',to:'b'},
    {id:'3',from:'b',to:'c'}, {id:'4',from:'c',to:'b'},
    {id:'5',from:'a',to:'a'}, {id:'6',from:'a',to:'hidden'}]};
  const direction = linkDirectionIn(view);
  assert.equal(direction('a','b'), 'outgoing');
  assert.equal(direction('b','a'), 'incoming');
  assert.equal(direction('b','c'), 'mutual');
  assert.equal(direction('a','a'), 'self');
  assert.equal(direction('b','b'), null);
  assert.equal(direction('a','c'), null);
  assert.equal(direction('a','hidden'), null);
  assert.deepEqual(shortestPath(view,'c','a'),
    {status:'found',nodeIds:['c','b','a'],edgeIds:['3','1']});
});

test('direction is stable for frozen, reordered and delimiter-containing IDs', () => {
  const view = {nodes:['a:b','c','a','b:c'].map(id => Object.freeze({id})), edges:[
    Object.freeze({id:'1',from:'a:b',to:'c'}), Object.freeze({id:'2',from:'b:c',to:'a'})]};
  Object.freeze(view.nodes); Object.freeze(view.edges); Object.freeze(view);
  const before = JSON.stringify(view);
  for (const snapshot of [view, {nodes:[...view.nodes].reverse(),edges:[...view.edges].reverse()}]) {
    const direction = linkDirectionIn(snapshot);
    assert.equal(direction('a:b','c'), 'outgoing');
    assert.equal(direction('a','b:c'), 'incoming');
  }
  assert.equal(JSON.stringify(view), before);
});
