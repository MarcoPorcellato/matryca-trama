const test = require('node:test');
const assert = require('node:assert/strict');
const { createPerformance } = require('../../apps/synthetic_demo/web/performance.js');
function fixture() {
  let time=0, id=0; const frames=new Map(), timers=new Map(), drawing=new Set(), events={};
  const target=()=>({addEventListener(n,f){(events[n] ||= new Set()).add(f)},removeEventListener(n,f){events[n]?.delete(f)}});
  const document={...target(),hidden:false}, window={...target(),devicePixelRatio:1,matchMedia:()=>({matches:false})};
  const calls=[]; let naturalDraw=true, redraws=0; const network={on(n,f){drawing.add(f)},off(n,f){drawing.delete(f)},redraw(){redraws++;for(const f of drawing)f()},getViewPosition(){return {x:3,y:4}},getScale(){return 2},moveTo(v){calls.push(v);if(naturalDraw)for(const f of drawing)f()}};
  const startup=[]; const tracker=createPerformance({clock:()=>time,raf:f=>{frames.set(++id,f);return id},cancelRaf:i=>frames.delete(i),setTimeout:f=>{timers.set(++id,f);return id},clearTimeout:i=>timers.delete(i),document,window,onStartup:x=>startup.push(x)});
  const step=t=>{time=t;const batch=[...frames.values()];frames.clear();batch.forEach(f=>f())};
  return {tracker,network,startup,step,calls,events,document,window,frames,timers,disableNaturalDraw(){naturalDraw=false},getRedraws(){return redraws}};
}
test('startup requires UI ready, a fresh draw, and the next frame',()=>{const f=fixture();f.tracker.bindRenderer(f.network);f.network.redraw();assert.equal(f.startup.length,0);f.tracker.markUIReady();assert.equal(f.startup.length,0);f.step(27);assert.deepEqual(f.startup,[{status:'available',elapsedMs:27}]);});
test('missing renderer and hidden startup report unavailable',()=>{const f=fixture();f.tracker.markUIReady();assert.equal(f.startup[0].reason,'missing-renderer');const g=fixture();g.document.hidden=true;g.tracker.bindRenderer(g.network);assert.equal(g.startup[0].reason,'hidden');});
test('controlled motion reports sampled cadence and restores camera',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);const p=f.tracker.startMeasurement();for(const t of [10,1010,2010,3010])f.step(t);const r=await p;assert.equal(r.status,'completed');assert.equal(r.drawingCount,3);assert.equal(r.rafIntervalP95Ms,1000);assert.deepEqual(f.calls.at(-1),{position:{x:3,y:4},scale:2,animation:false});assert.equal(f.frames.size,0);assert.equal(f.timers.size,0);});
test('cancellation restores camera and ignores stale frames',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);const p=f.tracker.startMeasurement();f.step(1);f.tracker.cancel();assert.deepEqual(await p,{status:'interrupted',reason:'cancelled'});assert.deepEqual(f.calls.at(-1),{position:{x:3,y:4},scale:2,animation:false});f.step(4000);});
test('no drawings or insufficient intervals cannot complete',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);f.disableNaturalDraw();const p=f.tracker.startMeasurement();f.step(1);f.step(3001);assert.deepEqual(await p,{status:'unavailable',reason:'no-samples'});});
test('hidden and reduced motion prevent motion',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);f.document.hidden=true;assert.equal((await f.tracker.startMeasurement()).reason,'hidden');f.document.hidden=false;f.window.matchMedia=()=>({matches:true});assert.equal((await f.tracker.startMeasurement()).reason,'reduced-motion');});

test('trusted input, resize, pagehide and DPR change interrupt and restore',async()=>{
  for (const kind of ['input','resize','pagehide','dpr']) {
    const f=fixture();f.tracker.bindRenderer(f.network);const p=f.tracker.startMeasurement();f.step(1);
    if(kind==='dpr'){f.window.devicePixelRatio=2;f.step(2)} else for(const handler of [...f.events[kind]]) handler({isTrusted:true});
    const result=await p;assert.equal(result.status,'interrupted');assert.equal(result.reason,kind==='input'?'interaction':kind==='dpr'?'dpr-change':kind);
    assert.deepEqual(f.calls.at(-1),{position:{x:3,y:4},scale:2,animation:false});
  }
});
test('late animation frame cannot beat watchdog deadline',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);const p=f.tracker.startMeasurement();f.step(1);f.step(5001);assert.deepEqual(await p,{status:'interrupted',reason:'timeout'});});
test('stale callback after cancel cannot move camera',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);const p=f.tracker.startMeasurement();const stale=[...f.frames.values()][0];f.tracker.cancel();await p;const count=f.calls.length;stale();assert.equal(f.calls.length,count);});
test('repeated runs remove listeners',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);for(let i=0;i<2;i++){const p=f.tracker.startMeasurement();f.tracker.cancel();await p;for(const [name,handlers] of Object.entries(f.events)) if(name!=='visibilitychange') assert.equal(handlers.size,0);}});
test('renderer exception restores and resolves',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);let first=true;const original=f.network.moveTo;f.network.moveTo=v=>{if(first){first=false;throw Error('move')}original(v)};const p=f.tracker.startMeasurement();f.step(1);assert.deepEqual(await p,{status:'unavailable',reason:'renderer-or-clock-error'});assert.deepEqual(f.calls.at(-1),{position:{x:3,y:4},scale:2,animation:false});});
test('missing browser capabilities and reduced motion support are unavailable',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);delete f.window.matchMedia;assert.equal((await f.tracker.startMeasurement()).reason,'missing-capability');for(const missing of ['clock','raf']){let result;const t=createPerformance({onStartup:r=>result=r,document:{hidden:false},[missing]:undefined});t.bindRenderer(f.network);assert.equal(result.reason,'missing-capability');}});
test('cleanup failure still restores and resolves',async()=>{const f=fixture();f.tracker.bindRenderer(f.network);f.document.removeEventListener=()=>{throw Error('cleanup')};const p=f.tracker.startMeasurement();f.tracker.cancel();assert.deepEqual(await p,{status:'unavailable',reason:'cleanup-error'});assert.deepEqual(f.calls.at(-1),{position:{x:3,y:4},scale:2,animation:false});});

test('watchdog interrupts without RAF progress and cleans up',async()=>{
  const f=fixture();f.tracker.bindRenderer(f.network);const p=f.tracker.startMeasurement();
  const watchdog=[...f.timers.values()][0];watchdog();
  assert.deepEqual(await p,{status:'interrupted',reason:'timeout'});
  assert.deepEqual(f.calls.at(-1),{position:{x:3,y:4},scale:2,animation:false});
  assert.equal(f.frames.size,0);assert.equal(f.timers.size,0);
  for(const [name,handlers] of Object.entries(f.events)) if(name!=='visibilitychange') assert.equal(handlers.size,0);
});

test('motion relies on renderer-scheduled draws without forced redraws',async()=>{
  const f=fixture();f.tracker.bindRenderer(f.network);const p=f.tracker.startMeasurement();
  for(const t of [10,1010,2010,3010])f.step(t);
  const r=await p;assert.equal(r.status,'completed');assert.equal(r.drawingCount,3);assert.equal(f.getRedraws(),0);
});
