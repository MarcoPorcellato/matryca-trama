/* DOM/renderer boundary doubles for the real synthetic app composition. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const state = require('../../apps/synthetic_demo/web/state.js');
const paths = require('../../apps/synthetic_demo/web/path.js');
const i18n = require('../../apps/synthetic_demo/web/i18n.js');
const theme = require('../../apps/synthetic_demo/web/theme.js');
const performance = require('../../apps/synthetic_demo/web/performance.js');

function mount(view, {renderer=true,draw=true,reducedMotion=false,viewport={width:1280,height:900}}={}) {
  const nodes = new Map(), listeners = new Map(), rafCallbacks=new Map(), timers=new Map();
  let now=0,nextHandle=0;
  let document, network;
  class Element {
    constructor(tag='div') {
      this.tag=tag;this.dataset={};this.style={};this.children=[];this.attributes={};
      this.listeners=new Map();this.disabled=false;this.value='';this.textContent='';
      this.maxScroll=1000;this.left=0;this.top=0;this.rebuilds=0;
    }
    set scrollTop(value) { this.top=Math.max(0,Math.min(this.maxScroll,value)); }
    get scrollTop() { return this.top; }
    set scrollLeft(value) { this.left=Math.max(0,Math.min(this.maxScroll,value)); }
    get scrollLeft() { return this.left; }
    append(...children) { this.children.push(...children); }
    replaceChildren(...children) { this.children=children;this.scrollTop=0;this.scrollLeft=0;this.rebuilds++; }
    setAttribute(key,value) {
      this.attributes[key]=String(value);
      if(key.startsWith('data-'))this.dataset[key.slice(5).replace(/-([a-z])/g,(_,letter)=>letter.toUpperCase())]=String(value);
    }
    getAttribute(key) {
      if(key.startsWith('data-')) {
        const dataKey=key.slice(5).replace(/-([a-z])/g,(_,letter)=>letter.toUpperCase());
        if(this.dataset[dataKey]!==undefined)return String(this.dataset[dataKey]);
      }
      return this.attributes[key] ?? null;
    }
    getBoundingClientRect() { return {left:100,top:200,right:900,bottom:800,width:800,height:600}; }
    addEventListener(type,fn) { this.listeners.set(type,[...(this.listeners.get(type)||[]),fn]); }
    removeEventListener(type,fn) { this.listeners.set(type,(this.listeners.get(type)||[]).filter(listener=>listener!==fn)); }
    emit(type,options={}) {
      const event={type,target:this,isTrusted:true,...options};
      document.emit(type,event);
      for(const fn of this.listeners.get(type)||[])fn(event);
    }
    focus() { document.activeElement=this; }
    querySelectorAll(tag) {
      return this.children.flatMap(child=>typeof child==='object'
        ? [...(child.tag===tag?[child]:[]),...child.querySelectorAll(tag)] : []);
    }
  }
  const html=fs.readFileSync(path.join(__dirname,'../../apps/synthetic_demo/web/index.html'),'utf8');
  for(const [,id] of html.matchAll(/\bid="([^"]+)"/g)) {
    const element=new Element();element.id=id;nodes.set(id,element);
  }
  const translatedNodes=[];
  for(const match of html.matchAll(/<([a-z][a-z0-9-]*)\b([^>]*)>/gi)) {
    const [,tag,rawAttributes]=match;
    const attributes=Object.fromEntries(Array.from(rawAttributes.matchAll(/([a-z][a-z0-9-]*)="([^"]*)"/gi),item=>[item[1],item[2]]));
    const id=attributes.id;
    const translationAttributes=Object.keys(attributes).filter(key=>key==='data-i18n'||key.startsWith('data-i18n-'));
    if (!id && !translationAttributes.length) continue;
    const element=id?(nodes.get(id)||new Element(tag)):new Element(tag);
    element.tag=tag;
    element.dataset={};
    for(const [key,value] of Object.entries(attributes)) {
      element.setAttribute(key,value);
      if(key.startsWith('data-')) {
        const dataKey=key.slice(5).replace(/-([a-z])/g,(_,letter)=>letter.toUpperCase());
        element.dataset[dataKey]=value;
      }
    }
    if(id) {element.id=id;nodes.set(id,element);}
    if('value' in attributes)element.value=attributes.value;
    if('checked' in attributes)element.checked=true;
    if('hidden' in attributes)element.hidden=true;
    const close=html.indexOf('</'+tag+'>',match.index+match[0].length);
    if(close>=0 && !html.slice(match.index+match[0].length,close).includes('<')) {
      element.textContent=html.slice(match.index+match[0].length,close);
    }
    if(translationAttributes.length)translatedNodes.push(element);
  }
  const contexts=['all','work','personal'].map(context=>Object.assign(new Element('button'),{dataset:{context}}));
  const categories=['note','project','journal','tag'].map(category=>Object.assign(new Element('input'),{dataset:{category}}));
  const page=new Element();
  const documentElement=new Element('html');documentElement.lang='en';documentElement.dataset={theme:'dark'};
  document={activeElement:null,scrollingElement:page,documentElement,hidden:false,createElement:tag=>new Element(tag),
    getElementById:id=>nodes.get(id),
    querySelectorAll:selector=>selector==='[data-context]'?contexts
      :selector==='[data-category]'?categories
      :selector.includes('data-i18n')?translatedNodes:[],
    addEventListener:(type,fn)=>listeners.set(type,[...(listeners.get(type)||[]),fn]),
    removeEventListener:(type,fn)=>listeners.set(type,(listeners.get(type)||[]).filter(listener=>listener!==fn)),
    emit:(type,event={})=>{for(const fn of listeners.get(type)||[])fn({...event,type,isTrusted:true});},
    // Native dispatch can run a microtask checkpoint between listener callbacks.
    emitNative:async(type,event={})=>{
      for(const fn of [...(listeners.get(type)||[])]) {
        if(!(listeners.get(type)||[]).includes(fn))continue;
        fn({...event,type,isTrusted:true});
        await new Promise(resolve=>setImmediate(resolve));
      }
    }};
  nodes.get('demo-data').textContent=JSON.stringify(view);
  class Network {
    constructor(element,data,options) {network=this;this.options=options;this.data=data;this.camera={x:0,y:0,scale:1};this.events=new Map();this.onceEvents=new Map();this.moves=[];this.focuses=[];this.pending=null;this.pendingDraw=null;}
    on(type,fn) {this.events.set(type,[...(this.events.get(type)||[]),fn]);}
    off(type,fn) {this.events.set(type,(this.events.get(type)||[]).filter(listener=>listener!==fn));}
    once(type,fn) {this.onceEvents.set(type,fn);}
    emit(type,event={}) {for(const fn of this.events.get(type)||[])fn(event);const fn=this.onceEvents.get(type);this.onceEvents.delete(type);fn?.(event);}
    getScale() {return this.camera.scale;}
    getViewPosition() {return {x:this.camera.x,y:this.camera.y};}
    canvasToDOM(point) {return {x:point.x*this.camera.scale+400,y:point.y*this.camera.scale+300};}
    // Renderer camera changes enqueue a separate asynchronous draw, as vis does.
    moveTo(options) {
      this.moves.push(options);Object.assign(this.camera,options.position, {scale:options.scale??this.camera.scale});
      if(this.pendingDraw===null)this.pendingDraw=window.requestAnimationFrame(()=>{this.pendingDraw=null;this.redraw();});
    }
    redraw() {this.emit('afterDrawing');}
    fit() {this.moveTo({position:{x:0,y:0},scale:1,animation:false});}
    focus(id,options) {
      this.focuses.push(options);
      const n=view.nodes.find(n=>n.id===id), target={x:n.x??50,y:n.y??60,scale:options.scale};
      if(options.animation) {this.pending=target;this.camera={...target,x:target.x/2};}
      else this.camera=target;
    }
    finishAnimation() {if(this.pending)this.camera=this.pending;this.pending=null;this.emit('animationFinished');}
    selectNodes() {}
    unselectAll() {}
    setOptions(options) {this.options={...this.options,...options};}
  }
  class DataSet {constructor(items){this.items=new Map(items.map(item=>[item.id,item]));} update(items){for(const item of items)this.items.set(item.id,{...this.items.get(item.id),...item});} }
  const windowListeners=new Map();
  const colorTokens={
    dark:{
      '--graph-node-note':'#78dfbb','--graph-node-project':'#b5a0fc','--graph-node-journal':'#7bb5fa','--graph-node-tag':'#e6c17a',
      '--graph-text':'#e6edf3','--graph-edge':'#78909c','--graph-selected':'#c8f9e4','--graph-path':'#ffe5ab','--graph-background':'#0d1722',
      '--graph-community-1':'#78dfbb','--graph-community-2':'#b5a0fc','--graph-community-3':'#7bb5fa','--graph-community-4':'#e6c17a','--graph-community-5':'#f49e9e','--graph-community-6':'#78d4db',
    },
    light:{
      '--graph-node-note':'#006c50','--graph-node-project':'#6443a5','--graph-node-journal':'#145b9d','--graph-node-tag':'#805707',
      '--graph-text':'#172a2a','--graph-edge':'#526b65','--graph-selected':'#006c50','--graph-path':'#805707','--graph-background':'#eaf4f0',
      '--graph-community-1':'#006c50','--graph-community-2':'#6443a5','--graph-community-3':'#145b9d','--graph-community-4':'#805707','--graph-community-5':'#a02f3b','--graph-community-6':'#006b75',
    },
  };
  class CustomEvent { constructor(type,{detail}={}) {this.type=type;this.detail=detail;} }
  const window={document,TramaDemoState:state,TramaDemoPath:paths,TramaI18n:i18n,TramaPerformance:performance,
    performance:{now:()=>now},devicePixelRatio:2,innerWidth:viewport.width,innerHeight:viewport.height,
    requestAnimationFrame:callback=>{const id=++nextHandle;rafCallbacks.set(id,callback);return id;},
    cancelAnimationFrame:id=>rafCallbacks.delete(id),
    setTimeout:(callback,delay)=>{const id=++nextHandle;timers.set(id,{callback,delay});return id;},
    clearTimeout:id=>timers.delete(id),
    matchMedia:query=>({matches:query.includes('reduced-motion')?reducedMotion:false}),
    CustomEvent,
    addEventListener:(type,fn)=>windowListeners.set(type,[...(windowListeners.get(type)||[]),fn]),
    removeEventListener:(type,fn)=>windowListeners.set(type,(windowListeners.get(type)||[]).filter(listener=>listener!==fn)),
    dispatchEvent:event=>{for(const fn of windowListeners.get(event.type)||[])fn(event);},
    getComputedStyle:()=>({getPropertyValue:name=>colorTokens[documentElement.dataset.theme]?.[name]||''})};
  theme.attachTheme(window);
  if(renderer)window.vis={Network,DataSet};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../../apps/synthetic_demo/web/app.js'),'utf8'),{window,document});
  if(draw)network?.emit('afterDrawing');
  const click=id=>{const node=nodes.get(id);node.focus();if(!node.disabled)node.emit('click');};
  const select=id=>{const button=nodes.get('node-list').querySelectorAll('button').find(b=>b.dataset.nodeId===id);button.focus();button.emit('click');};
  const search=value=>{const input=nodes.get('search');input.value=value;input.focus();input.emit('input');};
  const setPresentation=value=>{
    if(network&&value.camera)network.camera={...value.camera};
    for(const [key,node]of[['page',page],['list',nodes.get('node-list')],['details',nodes.get('details')]]) {
      node.scrollLeft=value.scroll[key].x;node.scrollTop=value.scroll[key].y;
    }
  };
  const presentation=()=>({camera:network?{...network.camera}:null,scroll:Object.fromEntries(
    [['page',page],['list',nodes.get('node-list')],['details',nodes.get('details')]]
      .map(([key,node])=>[key,{x:node.scrollLeft,y:node.scrollTop}]))});
  const setTheme=value=>{const select=nodes.get('theme-select');select.value=value;select.emit('change');};
  const advanceFrame=time=>{
    now=time;
    const frames=Array.from(rafCallbacks.entries());
    for(const [id,callback] of frames)if(rafCallbacks.delete(id))callback(time);
  };
  const fireTimer=id=>{const timer=timers.get(id);if(timer){timers.delete(id);timer.callback();}};
  const emitWindow=(type,event={})=>{for(const fn of windowListeners.get(type)||[])fn({...event,type,isTrusted:true});};
  return {nodes,network,document,page,contexts,window,click,select,search,setPresentation,presentation,setTheme,
    advanceFrame,fireTimer,emitWindow,
    scroll:()=>document.emit('scroll',{target:page})};
}
module.exports={mount};
