const test = require('node:test');
const assert = require('node:assert/strict');
const {mount} = require('./app_harness.cjs');

test('scale list is bounded and selection is revealed when history travels', () => {
  const nodes = Array.from({length: 205}, (_, i) => ({id:`n${i}`,label:`Page ${i}`,
    category:'note',spaces:[],description:null,materialized:i!==150,degree:0,x:i,y:0}));
  const app = mount({scale:true,sourceNodeCount:210,journalCount:5,nodes,edges:[]});
  const list = () => app.nodes.get('node-list').querySelectorAll('button');
  assert.equal(list().length,100);
  app.click('list-next');
  assert.equal(list()[0].dataset.nodeId,'n100');
  app.select('n150');
  assert.equal(app.nodes.get('node-description').textContent,'No description available.');
  assert.equal(app.nodes.get('node-category').textContent,'Missing page');
  app.click('list-next');
  app.select('n201');
  app.click('history-back');
  assert.ok(list().some(row => row.dataset.nodeId === 'n150'));
  assert.equal(app.nodes.get('list-position').textContent,'101–200 of 205');
  assert.match(app.nodes.get('source-status').textContent,/210 source pages; 5 journal pages excluded/);
});

test('scale endpoints beyond the first list page use the complete Atlas', () => {
  const nodes = Array.from({length: 205}, (_, i) => ({id:`n${i}`,label:`Page ${i}`,
    category:'note',spaces:[],description:'No description provided.',degree:2,x:i,y:0}));
  const edges = nodes.slice(1).map((node, i) => ({id:`e${i}`,from:`n${i}`,to:node.id}));
  const app = mount({scale:true,sourceNodeCount:205,journalCount:0,nodes,edges});
  const start=app.nodes.get('path-start'), end=app.nodes.get('path-end');
  assert.equal(start.children.length,206);
  start.value='n101';start.emit('change');
  end.value='n204';end.emit('change');
  assert.match(app.nodes.get('path-result').textContent,/103 links/);
  assert.equal(app.nodes.get('path-steps').children.length,104);
});

test('small demo retains its full list and original controls', () => {
  const nodes = Array.from({length: 101}, (_, i) => ({id:`n${i}`,label:`Page ${i}`,
    category:'note',spaces:[],description:'Example',degree:0,x:i,y:0}));
  const app = mount({nodes,edges:[]});
  assert.equal(app.nodes.get('node-list').children.length,101);
  assert.notEqual(app.nodes.get('contexts').hidden,true);
  assert.notEqual(app.nodes.get('categories').hidden,true);
});
