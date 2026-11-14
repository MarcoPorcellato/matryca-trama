const test = require('node:test');
const assert = require('node:assert/strict');
const {mount} = require('./app_harness.cjs');

test('community controls present legend and update static rendering', () => {
  const nodes=[{id:'a',label:'Alpha',category:'note',spaces:[],degree:1,x:100,y:50,communityId:'c1',hub:true},
    {id:'b',label:'Beta',category:'note',spaces:[],degree:1,x:150,y:50,communityId:'c1',hub:false},
    {id:'c',label:'Gamma',category:'note',spaces:[],degree:0,x:300,y:50,communityId:'c2',hub:true}];
  const communities=[{id:'c1',label:'Community 1',size:2,hubId:'a',centerX:100,centerY:50},
    {id:'c2',label:'Community 2',size:1,hubId:'c',centerX:300,centerY:50}];
  const app=mount({scale:true,sourceNodeCount:3,journalCount:0,nodes,communities,edges:[{id:'e',from:'a',to:'b'}]});
  assert.match(app.nodes.get('community-legend').children[0].textContent,/Community 1.*2.*Alpha/);
  app.network.camera.scale=.2;app.network.emit('zoom');
  assert.equal(app.network.data.nodes.items.get('a').label,'');
  assert.equal(app.nodes.get('community-overlay').children[0].textContent,'1');
  assert.equal(app.network.data.nodes.items.get('a').font.size,55);
  assert.equal(app.network.data.nodes.items.get('b').label,'');
  const labels=app.nodes.get('label-mode');labels.value='selected';labels.emit('change');
  assert.equal(app.network.data.nodes.items.get('a').label,'');
  app.select('b');assert.equal(app.network.data.nodes.items.get('b').label,'Beta');
  assert.match(app.nodes.get('node-community').textContent,/Community 1/);
  const spacing=app.nodes.get('group-spacing');spacing.value='spread';spacing.emit('change');
  const rendered=app.network.data.nodes.items;
  assert.equal(rendered.get('b').x-rendered.get('a').x,50);
  assert.equal(rendered.get('c').x-rendered.get('a').x,250);
  const edges=app.nodes.get('edge-visibility');edges.checked=false;edges.emit('change');
  assert.equal(app.network.data.edges.items.get('e').hidden,true);
  const end=app.nodes.get('path-end');end.value='b';end.emit('change');
  const history=app.nodes.get('history-position').textContent;
  app.click('reset-appearance');
  assert.equal(app.nodes.get('history-position').textContent,history);
  assert.equal(app.nodes.get('path-end').value,'b');
  assert.match(app.nodes.get('node-label').textContent,/Beta/);
  assert.equal(rendered.get('b').x,150);
  assert.equal(app.network.data.edges.items.get('e').hidden,false);
});

test('spacing discards old cameras while preserving history, scroll and path with hidden links', () => {
  const nodes=['a','b','c'].map((id,i)=>({id,label:id,category:'note',spaces:[],degree:1,x:i*100,y:0,communityId:'c1',hub:i===0}));
  const communities=[{id:'c1',label:'Community 1',size:3,hubId:'a',centerX:100,centerY:0}];
  const edges=[{id:'e1',from:'a',to:'b'},{id:'e2',from:'b',to:'c'}];
  const app=mount({scale:true,sourceNodeCount:3,journalCount:0,nodes,communities,edges});
  const start=app.nodes.get('path-start'), end=app.nodes.get('path-end');
  start.value='a';start.emit('change');
  app.network.camera={x:123,y:456,scale:2};app.page.scrollTop=120;app.scroll();
  end.value='c';end.emit('change');
  app.network.camera={x:555,y:666,scale:2};app.page.scrollTop=240;app.scroll();
  const show=app.nodes.get('edge-visibility');show.checked=false;show.emit('change');
  assert.match(app.nodes.get('path-result').textContent,/2 links/);
  const spacing=app.nodes.get('group-spacing');spacing.value='spread';spacing.emit('change');
  app.click('history-back');
  assert.notEqual(app.network.camera.x,123);assert.equal(app.page.scrollTop,120);
  assert.equal(start.value,'a');assert.equal(end.value,'');
  app.click('history-forward');
  assert.notEqual(app.network.camera.x,555);assert.equal(app.page.scrollTop,240);
  assert.equal(start.value,'a');assert.equal(end.value,'c');
  assert.match(app.nodes.get('path-result').textContent,/2 links/);
  const camera={...app.network.camera}, step=app.nodes.get('history-position').textContent;
  app.network.camera.scale=.2;app.network.emit('zoom');
  assert.equal(app.network.data.nodes.items.get('a').label,'a');
  assert.equal(app.nodes.get('history-position').textContent,step);
  assert.equal(app.network.camera.x,camera.x);
});

test('button zoom and history restoration refresh hub labels across the zoom threshold', () => {
  const nodes=[{id:'a',label:'Alpha',category:'note',spaces:[],degree:0,x:0,y:0,communityId:'c1',hub:true},
    {id:'b',label:'Beta',category:'note',spaces:[],degree:0,x:100,y:0,communityId:'c1',hub:false}];
  const communities=[{id:'c1',label:'Community 1',size:2,hubId:'a',centerX:0,centerY:0}];
  const app=mount({scale:true,sourceNodeCount:2,journalCount:0,nodes,communities,edges:[]});
  app.network.camera.scale=.7;app.network.emit('zoom');
  assert.equal(app.network.data.nodes.items.get('a').label,'');
  assert.equal(app.nodes.get('community-overlay').children[0].textContent,'1');
  app.click('zoom-in');
  assert.equal(app.network.data.nodes.items.get('a').label,'Alpha');
  app.select('b');
  app.network.camera.scale=.5;app.network.emit('zoom');
  app.click('history-back');
  assert.equal(app.network.data.nodes.items.get('a').label,'Alpha');
  app.click('history-forward');
  assert.equal(app.network.data.nodes.items.get('a').label,'');
  assert.equal(app.nodes.get('node-label').textContent,'Beta');
});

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
  assert.match(app.nodes.get('source-status-text').textContent,/210 source pages; 5 journal pages excluded/);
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
  const withEdge=mount({nodes:nodes.slice(0,2),edges:[{id:'e',from:'n0',to:'n1'}]});
  assert.equal(withEdge.network.data.edges.items.get('e').color.opacity,1);
});
