const test = require('node:test');
const assert = require('node:assert/strict');
const {mount} = require('./app_harness.cjs');

function scaleView() {
  return {scale:true,fixtureVersion:'m1-scale-v3',fixtureSeed:'ui-seed',layoutVersion:'m1-link-layers-v1',
    sourceNodeCount:4,sourceReferenceCount:3,journalCount:1,atlasNodeCount:3,atlasReferenceCount:2,
    nodes:[
      {id:'a',label:'Alpha',category:'note',spaces:['work'],description:'Synthetic A',materialized:true,degree:1,x:0,y:0,communityId:'c1',hub:true},
      {id:'b',label:'Beta',category:'project',spaces:['personal'],description:'Synthetic B',materialized:true,degree:2,x:100,y:0,communityId:'c1',hub:false},
      {id:'c',label:'Gamma',category:'journal',spaces:['work'],description:'Synthetic C',materialized:false,degree:1,x:200,y:0,communityId:'c2',hub:true},
    ],
    communities:[
      {id:'c1',label:'Community 1',size:2,hubId:'a',centerX:50,centerY:0},
      {id:'c2',label:'Community 2',size:1,hubId:'c',centerX:200,centerY:0},
    ],
    edges:[{id:'ab',from:'a',to:'b'},{id:'bc',from:'b',to:'c'}]};
}

function report(app) {
  return JSON.parse(app.nodes.get('performance-report').textContent);
}

function requirePanel(app) {
  const present=app.nodes.has('performance-panel');
  assert.ok(present,'scale view should expose browser measurement details');
  return present;
}

async function settle() {
  await new Promise(resolve=>setImmediate(resolve));
}

function selectPath(app) {
  app.search('a');
  app.select('b');
  const start=app.nodes.get('path-start'), end=app.nodes.get('path-end');
  start.value='a';start.emit('change');
  end.value='c';end.emit('change');
  app.click('history-back');
  app.click('history-forward');
  return {start,end};
}

test('scale startup waits for fit, UI readiness, fresh draw and next frame; missing renderer stays unavailable', () => {
  const app=mount(scaleView());
  if (!requirePanel(app)) return;
  assert.equal(app.nodes.get('performance-panel').hidden,false);
  assert.equal(app.nodes.get('performance-report').getAttribute('data-status'),'pending');
  assert.equal(app.nodes.get('performance-run').disabled,true);
  app.advanceFrame(10);
  assert.equal(app.nodes.get('performance-startup').getAttribute('data-status'),'available');
  assert.match(app.nodes.get('performance-startup').textContent,/UI-ready proxy/i);
  assert.equal(app.nodes.get('performance-run').disabled,false);

  const rendererless=mount(scaleView(),{renderer:false});
  assert.equal(rendererless.nodes.get('performance-startup').getAttribute('data-status'),'unavailable');
  assert.match(rendererless.nodes.get('performance-startup').textContent,/renderer/i);
  assert.equal(rendererless.nodes.get('performance-run').disabled,true);
});

test('successful motion reports measured cadence and context while preserving graph presentation', async () => {
  const app=mount(scaleView());
  if (!requirePanel(app)) return;
  app.advanceFrame(10);
  const {start,end}=selectPath(app);
  app.network.camera={x:37,y:59,scale:.8};
  app.page.scrollTop=19;app.nodes.get('node-list').scrollTop=27;app.nodes.get('details').scrollTop=11;
  const before={
    history:app.nodes.get('history-position').textContent,query:app.nodes.get('search').value,
    selected:app.nodes.get('node-label').textContent,start:start.value,end:end.value,
    camera:{...app.network.camera},scroll:[app.page.scrollTop,app.nodes.get('node-list').scrollTop,app.nodes.get('details').scrollTop],
    settings:[app.nodes.get('group-spacing').value,app.nodes.get('label-mode').value,
      app.nodes.get('edge-visibility').checked,app.nodes.get('edge-opacity').value],
  };

  app.click('performance-run');
  assert.equal(app.nodes.get('performance-run').disabled,true);
  assert.equal(app.nodes.get('performance-stop').disabled,false);
  assert.equal(app.nodes.get('performance-report').getAttribute('data-status'),'running');
  for(const time of [11,1011,2011,3011])app.advanceFrame(time);
  await settle();

  assert.equal(app.nodes.get('performance-report').getAttribute('data-status'),'completed');
  const result=report(app);
  assert.equal(result.measurement.status,'completed');
  assert.equal(result.measurement.durationMs,3001);
  assert.ok(result.measurement.rafCount>=3);
  assert.ok(result.measurement.rafCadenceHz>0);
  assert.ok(result.measurement.rafIntervalP95Ms>0);
  assert.ok(result.measurement.drawingCount>0);
  assert.equal(result.context.fixtureVersion,'m1-scale-v3');
  assert.equal(result.context.layoutVersion,'m1-link-layers-v1');
  assert.equal(result.context.fixtureSeed,'ui-seed');
  assert.deepEqual(result.context.graph,{sourcePages:4,sourceReferences:3,journalPagesExcluded:1,
    atlasPages:3,atlasReferences:2,visiblePages:3,visibleReferences:2,drawnReferences:2});
  assert.equal(result.context.view.searchActive,true);
  assert.equal(result.context.view.selected,true);
  assert.deepEqual(result.context.view.path,{start:true,end:true});
  assert.equal('searchText' in result.context.view,false);
  assert.equal(app.nodes.get('performance-run').disabled,false);
  assert.equal(app.nodes.get('performance-stop').disabled,true);
  assert.deepEqual({
    history:app.nodes.get('history-position').textContent,query:app.nodes.get('search').value,
    selected:app.nodes.get('node-label').textContent,start:start.value,end:end.value,
    camera:{...app.network.camera},scroll:[app.page.scrollTop,app.nodes.get('node-list').scrollTop,app.nodes.get('details').scrollTop],
    settings:[app.nodes.get('group-spacing').value,app.nodes.get('label-mode').value,
      app.nodes.get('edge-visibility').checked,app.nodes.get('edge-opacity').value],
  },before);
});

test('trusted search interrupts before the search handler and does not rewind newer state', async () => {
  const app=mount(scaleView());
  if (!requirePanel(app)) return;
  app.advanceFrame(10);
  const {start,end}=selectPath(app);
  app.nodes.get('language-select').value='it';app.nodes.get('language-select').emit('change');
  app.network.camera={x:61,y:43,scale:.9};
  app.nodes.get('node-list').scrollTop=27;
  const beforeHistory=app.nodes.get('history-position').textContent;
  const camera={...app.network.camera};

  app.click('performance-run');
  app.advanceFrame(20);
  app.search('Alpha');
  await settle();

  assert.equal(app.nodes.get('performance-report').getAttribute('data-status'),'interrupted');
  assert.match(app.nodes.get('performance-status').textContent,/interrott/i);
  const result=report(app);
  assert.equal(result.measurement.status,'interrupted');
  assert.equal(result.measurement.reason,'interaction');
  assert.equal(result.context.view.searchActive,true);
  assert.equal('searchText' in result.context.view,false);
  assert.equal(app.nodes.get('search').value,'Alpha');
  assert.notEqual(app.nodes.get('history-position').textContent,beforeHistory);
  assert.equal(app.nodes.get('path-start').value,'a');
  assert.equal(app.nodes.get('path-end').value,'');
  assert.deepEqual(app.network.camera,camera);
  assert.equal(app.nodes.get('node-list').scrollTop,0);
  assert.equal(start.value,'a');
  assert.equal(end.value,'');
});

test('Stop remains available during motion and reduced motion disables the check', async () => {
  const app=mount(scaleView());
  if (!requirePanel(app)) return;
  app.advanceFrame(10);
  app.click('performance-run');
  app.advanceFrame(20);
  app.click('performance-stop');
  await settle();
  assert.equal(app.nodes.get('performance-report').getAttribute('data-status'),'interrupted');
  assert.equal(report(app).measurement.reason,'stopped');

  const reduced=mount(scaleView(),{reducedMotion:true});
  if (!requirePanel(reduced)) return;
  reduced.advanceFrame(10);
  assert.equal(reduced.nodes.get('performance-run').disabled,true);
  assert.match(reduced.nodes.get('performance-status').textContent,/reduced motion/i);
});

test('hiding the page interrupts motion and restores the original camera before result rendering', async () => {
  const app=mount(scaleView());
  if (!requirePanel(app)) return;
  app.advanceFrame(10);
  app.network.camera={x:24,y:38,scale:.75};
  const camera={...app.network.camera};
  app.click('performance-run');
  app.advanceFrame(20);
  assert.notDeepEqual(app.network.camera,camera);
  app.document.hidden=true;
  app.document.emit('visibilitychange');
  assert.deepEqual(app.network.camera,camera);
  await settle();
  assert.equal(app.nodes.get('performance-report').getAttribute('data-status'),'interrupted');
  assert.equal(report(app).measurement.reason,'hidden');
});

test('native Stop intent survives a microtask checkpoint between capture listeners', async () => {
  const app=mount(scaleView());
  app.advanceFrame(10);
  app.click('performance-run');
  app.advanceFrame(20);
  await app.document.emitNative('pointerdown',{target:app.nodes.get('performance-stop')});
  await settle();
  assert.equal(report(app).measurement.status,'interrupted');
  assert.equal(report(app).measurement.reason,'stopped');
});
