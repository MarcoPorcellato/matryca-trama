const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {mount} = require('./app_harness.cjs');

const i18nPath = path.join(__dirname, '../../apps/synthetic_demo/web/i18n.js');

function loadI18n() {
  assert.ok(fs.existsSync(i18nPath), 'shared i18n catalog should exist');
  return require(i18nPath);
}

function view() {
  return {scale:true,sourceNodeCount:3,journalCount:0,
    nodes:[
      {id:'a',label:'Alpha',category:'note',spaces:['work'],description:'Keep this description.',materialized:true,degree:1,x:0,y:0,communityId:'c1',hub:true},
      {id:'b',label:'Beta',category:'project',spaces:['personal'],description:'Keep this page content.',materialized:true,degree:2,x:100,y:0,communityId:'c1',hub:false},
      {id:'c',label:'Gamma',category:'journal',spaces:['work'],description:'Keep this title too.',materialized:false,degree:1,x:200,y:0,communityId:'c2',hub:true},
    ],
    communities:[
      {id:'c1',label:'Community 1',size:2,hubId:'a',centerX:50,centerY:0},
      {id:'c2',label:'Community 2',size:1,hubId:'c',centerX:200,centerY:0},
    ],
    edges:[{id:'ab',from:'a',to:'b'},{id:'bc',from:'b',to:'c'}]};
}

test('shared catalog exports only translate and provides English fallback, plural forms, and interpolation', () => {
  const i18n = loadI18n();
  assert.deepEqual(Object.keys(i18n), ['translate']);
  assert.equal(i18n.translate('it', 'language.label'), 'Lingua');
  assert.equal(i18n.translate('fr', 'language.label'), 'Language');
  assert.equal(i18n.translate('it', 'count.page', {count:1}), '1 pagina');
  assert.equal(i18n.translate('it', 'count.page', {count:3}), '3 pagine');
  assert.equal(i18n.translate('it', 'count.source_page', {count:1}), '1 pagina sorgente');
  assert.equal(i18n.translate('it', 'count.journal_page', {count:2}), '2 pagine di diario');
  assert.equal(i18n.translate('it', 'list.position', {first:2,last:4,total:10}), '2–4 di 10');
  assert.throws(() => i18n.translate('it', 'missing.key'), /Unknown translation key/);
});

test('Italian switch updates static text, accessible names, and statuses without changing graph or navigation', () => {
  const app = mount(view());
  const language = app.nodes.get('language-select');
  assert.ok(language, 'language selector should be present');
  if (!language) return;

  assert.equal(app.document.documentElement.lang, 'en');
  app.search('a');
  app.select('b');
  const start = app.nodes.get('path-start'), end = app.nodes.get('path-end');
  start.value='a';start.emit('change');
  end.value='c';end.emit('change');
  app.click('history-back');
  app.click('history-forward');

  app.network.camera={x:77,y:88,scale:.7};
  app.page.scrollTop=17;
  app.nodes.get('node-list').scrollTop=31;
  app.nodes.get('details').scrollTop=13;
  const before={
    history:app.nodes.get('history-position').textContent,
    pathStart:start.value,pathEnd:end.value,
    camera:{...app.network.camera},
    scroll:[app.page.scrollTop,app.nodes.get('node-list').scrollTop,app.nodes.get('details').scrollTop],
  };

  language.focus();language.value='it';language.emit('change');

  assert.equal(app.document.documentElement.lang, 'it');
  assert.equal(app.document.activeElement, language);
  assert.equal(app.nodes.get('credits-title').textContent, 'Una demo, tanti fili');
  assert.equal(language.getAttribute('aria-label'), 'Lingua');
  assert.equal(app.nodes.get('search').getAttribute('placeholder'), 'Cerca una pagina, un’idea…');
  assert.match(app.nodes.get('status').textContent, /Visibili: .* nodi e .* collegamenti/);
  assert.match(app.nodes.get('history-position').getAttribute('aria-label'), /Passaggio/);
  assert.match(app.nodes.get('path-result').textContent, /2 collegamenti/);
  assert.equal(app.nodes.get('node-label').textContent, 'Beta');
  assert.equal(app.nodes.get('node-description').textContent, 'Keep this page content.');
  assert.deepEqual(app.nodes.get('node-spaces').children.map(space=>space.textContent), ['Personale']);
  assert.equal(app.nodes.get('renderer-licenses').textContent, '@@LICENSES@@');
  assert.deepEqual({
    history:app.nodes.get('history-position').textContent,
    pathStart:start.value,pathEnd:end.value,
    camera:{...app.network.camera},
    scroll:[app.page.scrollTop,app.nodes.get('node-list').scrollTop,app.nodes.get('details').scrollTop],
  }, before);

  app.click('history-back');
  assert.equal(start.value, 'a');
  assert.equal(end.value, '');
  app.click('history-forward');
  assert.equal(start.value, 'a');
  assert.equal(end.value, 'c');
});

test('Italian interface still works when renderer is absent', () => {
  const app = mount(view(), {renderer:false});
  const language = app.nodes.get('language-select');
  assert.ok(language, 'language selector should be present');
  if (!language) return;
  app.select('b');
  const categoryColor=app.nodes.get('node-category').style.color;
  assert.equal(categoryColor, '#6443a5');
  app.setTheme('dark');
  assert.equal(app.nodes.get('node-category').style.color, '#b5a0fc');
  language.value='it';language.emit('change');
  assert.equal(app.document.documentElement.lang, 'it');
  assert.match(app.nodes.get('status').textContent, /Visibili: .* nodi e .* collegamenti/);
});

test('theme repaint changes renderer palette without changing navigation, camera, scroll, or settings', () => {
  const app=mount(view());
  app.search('a');
  app.select('b');
  const start=app.nodes.get('path-start'), end=app.nodes.get('path-end');
  start.value='a';start.emit('change');
  end.value='c';end.emit('change');
  app.nodes.get('group-spacing').value='spread';app.nodes.get('group-spacing').emit('change');
  app.nodes.get('label-mode').value='selected';app.nodes.get('label-mode').emit('change');
  app.nodes.get('edge-visibility').checked=false;app.nodes.get('edge-visibility').emit('change');
  app.nodes.get('edge-opacity').value='0.4';app.nodes.get('edge-opacity').emit('input');
  app.network.camera={x:37,y:59,scale:.8};
  app.page.scrollTop=19;app.nodes.get('node-list').scrollTop=27;app.nodes.get('details').scrollTop=11;
  app.nodes.get('community-legend').scrollTop=8;
  const before={
    history:app.nodes.get('history-position').textContent,
    start:start.value,end:end.value,selected:app.nodes.get('node-label').textContent,
    camera:{...app.network.camera},
    scroll:[app.page.scrollTop,app.nodes.get('node-list').scrollTop,app.nodes.get('details').scrollTop,app.nodes.get('community-legend').scrollTop],
    settings:[app.nodes.get('group-spacing').value,app.nodes.get('label-mode').value,
      app.nodes.get('edge-visibility').checked,app.nodes.get('edge-opacity').value],
  };
  assert.equal(app.network.data.nodes.items.get('a').color.background,'#006c50');
  assert.equal(app.nodes.get('node-category').style.color,'#6443a5');

  app.setTheme('dark');

  assert.equal(app.network.data.nodes.items.get('a').color.background,'#78dfbb');
  assert.equal(app.nodes.get('node-category').style.color,'#b5a0fc');
  assert.deepEqual({
    history:app.nodes.get('history-position').textContent,
    start:start.value,end:end.value,selected:app.nodes.get('node-label').textContent,
    camera:{...app.network.camera},
    scroll:[app.page.scrollTop,app.nodes.get('node-list').scrollTop,app.nodes.get('details').scrollTop,app.nodes.get('community-legend').scrollTop],
    settings:[app.nodes.get('group-spacing').value,app.nodes.get('label-mode').value,
      app.nodes.get('edge-visibility').checked,app.nodes.get('edge-opacity').value],
  },before);

  app.setTheme('light');
  assert.equal(app.network.data.nodes.items.get('a').color.background,'#006c50');
  assert.equal(app.nodes.get('node-category').style.color,'#6443a5');
  assert.deepEqual({
    history:app.nodes.get('history-position').textContent,
    start:start.value,end:end.value,selected:app.nodes.get('node-label').textContent,
    camera:{...app.network.camera},
    scroll:[app.page.scrollTop,app.nodes.get('node-list').scrollTop,app.nodes.get('details').scrollTop,app.nodes.get('community-legend').scrollTop],
    settings:[app.nodes.get('group-spacing').value,app.nodes.get('label-mode').value,
      app.nodes.get('edge-visibility').checked,app.nodes.get('edge-opacity').value],
  },before);
});

test('neighbor direction labels translate in both directions without changing navigation', () => {
  const nodes=['a','b','c','d'].map((id,i)=>({id,label:id,category:'note',spaces:[],degree:1,x:i*100,y:0}));
  const edges=[{id:'aa',from:'a',to:'a'},{id:'ab',from:'a',to:'b'},{id:'ba',from:'b',to:'a'},
    {id:'ca',from:'c',to:'a'},{id:'ad',from:'a',to:'d'}];
  const app=mount({scale:true,sourceNodeCount:4,journalCount:0,nodes,edges},{renderer:false});
  app.select('a');
  const labels=()=>Object.fromEntries(app.nodes.get('neighbors').querySelectorAll('button').map(row=>[
    row.dataset.nodeId,row.querySelectorAll('small')[0].textContent
  ]));
  const language=app.nodes.get('language-select');
  const history=app.nodes.get('history-position').textContent;
  assert.deepEqual(labels(),{a:'Self-link',b:'Both ways',c:'Incoming link',d:'Outgoing link'});
  language.value='it';language.emit('change');
  assert.deepEqual(labels(),{a:'Autocollegamento',b:'Entrambe le direzioni',c:'Link in entrata',d:'Link in uscita'});
  assert.equal(app.nodes.get('node-label').textContent,'a');
  assert.equal(app.nodes.get('history-position').textContent,history);
  language.value='en';language.emit('change');
  assert.deepEqual(labels(),{a:'Self-link',b:'Both ways',c:'Incoming link',d:'Outgoing link'});
  assert.equal(app.nodes.get('history-position').textContent,history);
});

test('direction text follows navigation without changing it', () => {
  const alpha='<b>Origine $& {target}</b>';
  const beta='Pagina italiana con un titolo molto lungo che deve rimanere interamente leggibile';
  const nodes=[['a',alpha],['b',beta],['c','Gamma'],['d','Isolated']]
    .map(([id,label],i)=>({id,label,category:'note',spaces:[],degree:1,x:i*100,y:0}));
  const edges=[{id:'ab',from:'a',to:'b'},{id:'bc',from:'b',to:'c'},{id:'cb',from:'c',to:'b'}];
  for (const renderer of [true,false]) {
    const app=mount({scale:true,sourceNodeCount:4,journalCount:0,nodes,edges},{renderer});
    const start=app.nodes.get('path-start'),end=app.nodes.get('path-end');
    const steps=()=>app.nodes.get('path-steps').children.map(row=>row.textContent);
    app.select('b');start.value='c';start.emit('change');
    assert.deepEqual(steps(),[]);
    if (renderer) app.network.camera={x:23,y:45,scale:.9};
    app.page.scrollTop=13;app.scroll();
    const beforeEnd=app.presentation();
    end.value='a';end.emit('change');
    assert.deepEqual(steps(),['Gamma',`${beta} — Gamma and ${beta} link to each other.`,
      `${alpha} — ${alpha} links to ${beta}.`]);
    if (renderer) app.network.camera={x:79,y:83,scale:.7};
    app.page.scrollTop=22;app.scroll();
    const afterEnd=app.presentation();
    const history=app.nodes.get('history-position').textContent;
    const language=app.nodes.get('language-select');language.value='it';language.emit('change');
    app.setTheme('dark');
    const strokes=app.nodes.get('edge-visibility');strokes.checked=false;strokes.emit('change');
    const italian=['Gamma',`${beta} — Gamma e ${beta} si collegano a vicenda.`,
      `${alpha} — ${alpha} rimanda a ${beta}.`];
    assert.deepEqual(steps(),italian);
    assert.equal(app.nodes.get('path-steps').children[2].children.length,0);
    assert.equal(app.nodes.get('node-label').textContent,beta);
    assert.equal(app.nodes.get('history-position').textContent,history);
    assert.deepEqual([start.value,end.value],['c','a']);
    assert.deepEqual(app.presentation(),afterEnd);
    app.click('history-back');
    assert.deepEqual([start.value,end.value],['c','']);
    assert.deepEqual(steps(),[]);
    assert.deepEqual(app.presentation(),beforeEnd);
    app.click('history-forward');
    assert.deepEqual([start.value,end.value],['c','a']);
    assert.deepEqual(steps(),italian);
    assert.deepEqual(app.presentation(),afterEnd);
    app.search('Origine');
    assert.deepEqual(steps(),[]);
    app.click('history-back');
    assert.deepEqual(steps(),italian);
    start.value='a';start.emit('change');
    assert.deepEqual(steps(),[alpha]);
    end.value='d';end.emit('change');
    assert.deepEqual(steps(),[]);
    assert.equal(app.nodes.get('path-steps').hidden,true);
    end.value='';end.emit('change');
    assert.deepEqual(steps(),[]);
  }
});
