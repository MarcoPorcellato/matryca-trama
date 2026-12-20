/* Trama presentation composition over the local fictional view and renderer. */
(function () {
  'use strict';
  const view = JSON.parse(document.getElementById('demo-data').textContent);
  const { initialHistory, historyState, reduceHistory, historyPresentation, rememberPresentation,
    visibleGraph, neighbors, suggestedNode } = window.TramaDemoState;
  const { shortestPath, linkDirectionIn } = window.TramaDemoPath;
  const categories = {
    note:{label:'node.category.note',token:'--graph-node-note',fallback:'#78dfbb'},
    project:{label:'node.category.project',token:'--graph-node-project',fallback:'#b5a0fc'},
    journal:{label:'node.category.journal',token:'--graph-node-journal',fallback:'#7bb5fa'},
    tag:{label:'node.category.tag',token:'--graph-node-tag',fallback:'#e6c17a'},
  };
  let language = 'en';
  const t = (key, vars) => window.TramaI18n.translate(language,key,vars);
  const byId = new Map(view.nodes.map(n => [n.id,n]));
  let displayLabels = new Map();
  function displayLabelsIn(current) {
    const labels=new Map(current.nodes.map(node=>[node.id,node.label || node.id]));
    const counts=new Map();
    for (const label of labels.values()) counts.set(label,(counts.get(label) || 0)+1);
    const reserved=new Set(labels.values());
    for (const id of [...labels.keys()].sort()) {
      const label=labels.get(id);
      if (counts.get(label)===1) continue;
      const base=label+' ('+id+')';
      let candidate=base;
      for (let suffix=2;reserved.has(candidate);suffix++) candidate=base+' · '+suffix;
      labels.set(id,candidate);reserved.add(candidate);
    }
    return labels;
  }
  const labelFor = node => view.scale ? (displayLabels.get(node.id) ?? (node.label || node.id)) : node.label;
  const $ = id => document.getElementById(id);
  let history = initialHistory();
  let state = historyState(history);
  let network = null, graphNodes = null, graphEdges = null;
  let presenting = false, initialFitPending = true;
  let performanceTracker = null, performanceStartup = {status:'pending'}, performanceStartupContext = null;
  let performanceUiState = 'pending', performanceOutcome = null, activePerformance = null;
  const communities = view.communities || [];
  const communityById = new Map(communities.map((group,index)=>[group.id,{...group,index}]));
  const defaultCommunityPalette = ['#78dfbb','#b5a0fc','#7bb5fa','#e6c17a','#ed9fb1','#9bd5df'];
  let palette = defaultCommunityPalette.slice();
  let rendererPalette = {
    text:'#bfced7',edge:'#365363',selected:'#f2fff8',path:'#ffe5ab',background:'#0d1722',
    category:Object.fromEntries(Object.entries(categories).map(([key,value])=>[key,value.fallback])),
  };
  function cssColor(name, fallback) {
    if (typeof window.getComputedStyle !== 'function') return fallback;
    const value=window.getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return value || fallback;
  }
  function readRendererPalette() {
    palette=defaultCommunityPalette.map((fallback,index)=>cssColor('--graph-community-'+(index+1),fallback));
    rendererPalette={
      text:cssColor('--graph-text','#bfced7'),
      edge:cssColor('--graph-edge','#365363'),
      selected:cssColor('--graph-selected','#f2fff8'),
      path:cssColor('--graph-path','#ffe5ab'),
      background:cssColor('--graph-background','#0d1722'),
      category:Object.fromEntries(Object.entries(categories).map(([key,value])=>[key,cssColor(value.token,value.fallback)])),
    };
  }
  function categoryColor(category) {
    return rendererPalette.category[category] || rendererPalette.category.note;
  }
  function categoryLabel(category) {
    return t(categories[category]?.label || 'node.category.note');
  }
  let spacing = 'balanced', labelMode = 'hubs', edgesVisible = true, edgeOpacity = .6;
  function nodeColor(node) {
    const group = communityById.get(node.communityId);
    return group ? palette[group.index % palette.length] : categoryColor(node.category);
  }
  function nodePosition(node, selectedSpacing=spacing) {
    const group=communityById.get(node.communityId);
    const factor={compact:.8,balanced:1,spread:1.25}[selectedSpacing];
    return group ? {x:group.centerX*factor+(node.x-group.centerX),
      y:group.centerY*factor+(node.y-group.centerY)} : {x:node.x,y:node.y};
  }
  function nodeLabel(node, pathNodes) {
    if (!view.scale) return node.label;
    if (node.id===state.selected || pathNodes.has(node.id)) return labelFor(node);
    if (labelMode!=='hubs' || !node.hub) return '';
    const group=communityById.get(node.communityId);
    return group && network && network.getScale()<.8 ? '' : labelFor(node);
  }
  function labelFont() {
    return view.scale && network && network.getScale()<.8
      ? Math.min(110,Math.max(13,11/Math.max(.01,network.getScale()))) : 13;
  }
  function refreshLabels() {
    if (!network || !view.scale) return;
    const path=shortestPath(visibleGraph(view,state),state.pathStart,state.pathEnd);
    const pathNodes=new Set(path.nodeIds);
    graphNodes.update(view.nodes.map(node=>({id:node.id,label:nodeLabel(node,pathNodes),
      font:{size:labelFont(),color:pathNodes.has(node.id)?rendererPalette.path:rendererPalette.text}})));
    updateCommunityOverlay();
  }
  function updateCommunityOverlay() {
    const overlay=$('community-overlay');
    if (!network || !view.scale || network.getScale()>=.8 || labelMode!=='hubs') {
      overlay.replaceChildren();return;
    }
    const current=visibleGraph(view,state);
    const visible=new Set(current.nodes.map(node=>node.communityId));
    const pathNodes=new Set(shortestPath(current,state.pathStart,state.pathEnd).nodeIds);
    const highlighted=new Set(current.nodes.filter(node=>node.id===state.selected || pathNodes.has(node.id)).map(node=>node.communityId));
    const rect=$('graph').getBoundingClientRect(), factor={compact:.8,balanced:1,spread:1.25}[spacing];
    const markers=[];
    for (const group of communities) {
      if (!visible.has(group.id) || (group.size<=2 && !highlighted.has(group.id))) continue;
      const point=network.canvasToDOM({x:group.centerX*factor,y:group.centerY*factor});
      if (point.x<0 || point.y<0 || point.x>rect.width || point.y>rect.height) continue;
      const marker=element('span','community-marker',String(communityById.get(group.id).index+1));
      marker.style.left=point.x+'px';marker.style.top=point.y+'px';markers.push(marker);
    }
    overlay.replaceChildren(...markers);
  }
  const pageSize = 100;
  let listPage = 0;
  if (view.scale) {
    $('contexts').hidden=true;
    $('categories').hidden=true;
    $('list-pagination').hidden=false;
    $('inspector-note').hidden=true;
    $('subtitle').textContent=t('intro.scale_subtitle');
  }
  if (view.scale && communities.length) {
    $('community-settings').hidden=false;
  }
  function scrollTargets() {
    return {page:document.scrollingElement,list:$('node-list'),details:$('details')};
  }
  function capturePresentation() {
    const position = network && network.getViewPosition();
    return {camera:position ? {x:position.x,y:position.y,scale:network.getScale()} : null,
      scroll:Object.fromEntries(Object.entries(scrollTargets()).map(([key,node])=>
        [key,{x:Math.max(0,node.scrollLeft),y:Math.max(0,node.scrollTop)}]))};
  }
  function rememberCurrentPresentation() {
    if (!presenting) history=rememberPresentation(history,capturePresentation());
  }
  function restorePresentation(snapshot) {
    if (network && snapshot.camera) network.moveTo({
      position:{x:snapshot.camera.x,y:snapshot.camera.y},scale:snapshot.camera.scale,animation:false});
    refreshLabels();
    for (const [key,node] of Object.entries(scrollTargets())) {
      node.scrollLeft=snapshot.scroll[key].x;node.scrollTop=snapshot.scroll[key].y;
    }
  }
  function element(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function applyStaticTranslations() {
    const selector='[data-i18n], [data-i18n-aria-label], [data-i18n-placeholder], [data-i18n-title]';
    for (const node of document.querySelectorAll(selector)) {
      if (node.dataset.i18n) node.textContent=t(node.dataset.i18n);
      for (const [dataKey,attribute] of [['i18nAriaLabel','aria-label'],['i18nPlaceholder','placeholder'],['i18nTitle','title']]) {
        if (node.dataset[dataKey]) node.setAttribute(attribute,t(node.dataset[dataKey]));
      }
    }
  }
  function renderSourceHeader() {
    $('subtitle').textContent=t(view.scale?'intro.scale_subtitle':'intro.subtitle');
    if (view.scale) {
      $('source-status-text').textContent=t('source.scale',{
        sources:t('count.source_page',{count:view.sourceNodeCount}),
        journals:t('count.journal_page',{count:view.journalCount}),
      });
      $('source-fictional').hidden=true;
    } else {
      $('source-status-text').textContent=t('source.no_graph');
      $('source-fictional').hidden=false;
    }
  }
  function renderCommunityLegend() {
    if (!view.scale || !communities.length) return;
    const legend=$('community-legend');
    const scrollTop=legend.scrollTop;
    legend.replaceChildren(...communities.map(group=>{
      const meta=communityById.get(group.id), hub=byId.get(group.hubId);
      const hubLabel=hub?t('community.legend.hub',{label:hub.label}):'';
      const name=t('community.name',{index:meta.index+1});
      const item=element('li','',t('community.legend.item',{
        name,pages:countLabel(group.size,'page'),hub:hubLabel,
      }));
      item.style.color=palette[meta.index % palette.length];
      return item;
    }));
    legend.scrollTop=scrollTop;
  }
  function reducedMotionEnabled() {
    try { return typeof window.matchMedia==='function' && window.matchMedia('(prefers-reduced-motion: reduce)').matches; }
    catch (_) { return false; }
  }
  function performanceReason(reason) {
    return t('performance.reason.'+(reason || 'unknown'));
  }
  function renderPerformanceStartup() {
    if (!$('performance-startup')) return;
    const node=$('performance-startup');
    node.dataset.status=performanceStartup.status;
    node.textContent=performanceStartup.status==='available'
      ? t('performance.startup.available',{elapsed:Math.round(performanceStartup.elapsedMs*10)/10})
      : performanceStartup.status==='pending' ? t('performance.startup.pending')
        : t('performance.startup.unavailable',{reason:performanceReason(performanceStartup.reason)});
    if (!activePerformance && !performanceOutcome) {
      const report=$('performance-report');
      report.textContent=JSON.stringify({startup:performanceStartup,context:performanceStartupContext},null,2);
      report.dataset.status=performanceStartup.status==='unavailable'?'unavailable':'pending';
    }
    if (!activePerformance && !performanceOutcome) {
      if (performanceStartup.status==='unavailable') performanceUiState='unavailable';
      else if (performanceStartup.status==='available') performanceUiState=reducedMotionEnabled()?'reduced':'ready';
    }
    renderPerformanceStatus();
    syncPerformanceControls();
  }
  function renderPerformanceStatus() {
    if (!$('performance-status')) return;
    const node=$('performance-status');
    if (activePerformance) node.textContent=t('performance.status.running');
    else if (performanceUiState==='pending') node.textContent=t('performance.startup.pending');
    else if (performanceUiState==='ready') node.textContent=t('performance.status.ready');
    else if (performanceUiState==='reduced') node.textContent=t('performance.status.reduced');
    else if (performanceUiState==='completed') node.textContent=t('performance.status.completed');
    else if (performanceUiState==='interrupted') node.textContent=t('performance.status.interrupted',{
      reason:performanceReason(performanceOutcome?.measurement?.reason),
    });
    else node.textContent=t('performance.status.unavailable',{
      reason:performanceReason(performanceOutcome?.measurement?.reason || performanceStartup.reason),
    });
  }
  function syncPerformanceControls() {
    if (!$('performance-run')) return;
    $('performance-run').disabled=Boolean(activePerformance) || !performanceTracker
      || performanceStartup.status!=='available' || reducedMotionEnabled();
    $('performance-stop').disabled=!activePerformance;
  }
  function setPerformanceStartup(result) {
    performanceStartup=result;
    performanceStartupContext=capturePerformanceContext();
    renderPerformanceStartup();
  }
  function abortPerformanceForIntent() {
    if (!activePerformance) return;
    activePerformance.userIntent=true;
    performanceTracker?.cancel();
    presenting=false;
    rememberCurrentPresentation();
  }
  function setLanguage(value) {
    const next=value==='it'?'it':'en';
    $('language-select').value=next;
    if (language===next) return;
    abortPerformanceForIntent();
    const snapshot=capturePresentation();
    const legendScroll=$('community-legend').scrollTop;
    language=next;
    document.documentElement.lang=language;
    applyStaticTranslations();
    renderSourceHeader();
    renderCommunityLegend();
    render();
    renderPerformanceStartup();
    renderPerformanceStatus();
    for (const [key,node] of Object.entries(scrollTargets())) {
      node.scrollLeft=snapshot.scroll[key].x;node.scrollTop=snapshot.scroll[key].y;
    }
    $('community-legend').scrollTop=legendScroll;
  }
  function repaintRendererPalette() {
    readRendererPalette();
    renderCommunityLegend();
    const selectedNode=byId.get(state.selected);
    if (selectedNode) $('node-category').style.color=categoryColor(selectedNode.category);
    if (!network || !graphNodes || !graphEdges) return;
    const current=visibleGraph(view,state);
    const path=shortestPath(current,state.pathStart,state.pathEnd);
    const pathNodes=new Set(path.nodeIds), pathEdges=new Set(path.edgeIds);
    graphNodes.update(view.nodes.map(node=>{
      const color=nodeColor(node), onPath=pathNodes.has(node.id);
      return {id:node.id,
        color:{background:color,border:onPath?rendererPalette.path:color,
          highlight:{background:color,border:rendererPalette.selected},
          hover:{background:color,border:rendererPalette.selected}},
        font:{size:labelFont(),color:onPath?rendererPalette.path:rendererPalette.text}};
    }));
    graphEdges.update(view.edges.map(edge=>{
      const onPath=pathEdges.has(edge.id);
      return {id:edge.id,color:{
        color:onPath?rendererPalette.path:rendererPalette.edge,
        highlight:rendererPalette.selected,hover:rendererPalette.selected,
        opacity:view.scale?edgeOpacity:1,
      }};
    }));
    if (typeof network.setOptions==='function') network.setOptions({
      nodes:{font:{color:rendererPalette.text,strokeColor:rendererPalette.background}},
      edges:{color:{color:rendererPalette.edge,highlight:rendererPalette.selected,hover:rendererPalette.selected}},
    });
  }
  function capturePerformanceContext() {
    const current=visibleGraph(view,state), bounds=$('graph').getBoundingClientRect();
    const browserWidth=Number(window.innerWidth ?? 0), browserHeight=Number(window.innerHeight ?? 0);
    const left=Number(bounds.left ?? 0), top=Number(bounds.top ?? 0);
    const right=left+Number(bounds.width ?? 0), bottom=top+Number(bounds.height ?? 0);
    const intersectionWidth=Math.max(0,Math.min(right,browserWidth)-Math.max(left,0));
    const intersectionHeight=Math.max(0,Math.min(bottom,browserHeight)-Math.max(top,0));
    const graphArea=Math.max(0,Number(bounds.width ?? 0)*Number(bounds.height ?? 0));
    const sourcePages=Number(view.sourceNodeCount ?? view.nodes.length);
    const sourceReferences=Number(view.sourceReferenceCount ?? view.edges.length);
    const journalPagesExcluded=Number(view.journalCount ?? 0);
    const atlasPages=Number(view.atlasNodeCount ?? view.nodes.length);
    const atlasReferences=Number(view.atlasReferenceCount ?? view.edges.length);
    const visiblePages=current.nodes.length;
    const visibleReferences=current.edges.length;
    return {
      sourceKind:'synthetic',fixtureVersion:view.fixtureVersion ?? null,fixtureSeed:view.fixtureSeed ?? null,
      layoutVersion:view.layoutVersion ?? null,
      graph:{sourcePages,sourceReferences,journalPagesExcluded,atlasPages,atlasReferences,visiblePages,
        visibleReferences,drawnReferences:edgesVisible?visibleReferences:0},
      browserViewport:{width:browserWidth,height:browserHeight},
      graphViewport:{width:bounds.width,height:bounds.height},
      graphVisibleFraction:graphArea?(intersectionWidth*intersectionHeight)/graphArea:0,
      devicePixelRatio:window.devicePixelRatio ?? null,
      visibility:document.hidden?'hidden':'visible',themeMode:$('theme-select').value || 'system',
      resolvedTheme:document.documentElement.dataset.theme || 'unknown',language,
      settings:{spacing,labelMode,edgesVisible,opacity:edgeOpacity},
      view:{selected:Boolean(state.selected),path:{start:Boolean(state.pathStart),end:Boolean(state.pathEnd)},
        scope:state.scope,searchActive:Boolean(state.query)},
      motionRecipe:{durationMs:3000,startScale:network?network.getScale():null,
        panAmplitudeCssPixels:{x:20,y:10},zoomAmplitudePercent:5},
    };
  }
  function runPerformanceMeasurement() {
    if (!view.scale || !performanceTracker || activePerformance) return;
    const run={context:capturePerformanceContext(),userIntent:false,stopRequested:false,listeners:[]};
    activePerformance=run;
    performanceOutcome=null;
    performanceUiState='running';
    presenting=true;
    syncPerformanceControls();
    renderPerformanceStatus();
    const report=$('performance-report');
    report.dataset.status='running';
    report.textContent=JSON.stringify({measurement:{status:'running'},context:run.context},null,2);
    const interaction=event=>{
      if (!event.isTrusted) return;
      if (event.target?.id==='performance-stop') { run.stopRequested=true;return; }
      if (event.target?.id==='performance-run') return;
      run.userIntent=true;
    };
    for (const type of ['pointerdown','keydown','wheel','input']) {
      document.addEventListener(type,interaction,true);
      run.listeners.push([type,interaction]);
    }
    // Record intent before the tracker can resolve and clean up during dispatch.
    let pending;
    try { pending=performanceTracker.startMeasurement(); }
    catch (_) { pending=Promise.resolve({status:'unavailable',reason:'setup-error'}); }
    Promise.resolve(pending).then(result=>{
      if (activePerformance!==run) return;
      for (const [type,listener] of run.listeners) document.removeEventListener(type,listener,true);
      activePerformance=null;
      presenting=false;
      if (run.userIntent) rememberCurrentPresentation();
      let measurement=result || {status:'unavailable',reason:'unknown'};
      if (run.stopRequested && measurement.status==='interrupted'
        && ['interaction','cancelled'].includes(measurement.reason)) {
        measurement={...measurement,reason:'stopped'};
      }
      performanceOutcome={measurement,context:run.context};
      performanceUiState=measurement.status;
      report.dataset.status=measurement.status;
      report.textContent=JSON.stringify(performanceOutcome,null,2);
      syncPerformanceControls();
      renderPerformanceStatus();
    }).catch(()=>{
      if (activePerformance!==run) return;
      for (const [type,listener] of run.listeners) document.removeEventListener(type,listener,true);
      activePerformance=null;presenting=false;
      performanceOutcome={measurement:{status:'unavailable',reason:'setup-error'},context:run.context};
      performanceUiState='unavailable';
      report.dataset.status='unavailable';
      report.textContent=JSON.stringify(performanceOutcome,null,2);
      syncPerformanceControls();renderPerformanceStatus();
    });
  }
  function initializePerformanceTracker() {
    if (!view.scale) { $('performance-panel').hidden=true;return; }
    $('performance-panel').hidden=false;
    const api=window.TramaPerformance;
    if (!api || typeof api.createPerformance!=='function') {
      setPerformanceStartup({status:'unavailable',reason:'missing-capability'});return;
    }
    const performanceApi=window.performance;
    const options={document,window,onStartup:setPerformanceStartup};
    if (performanceApi && typeof performanceApi.now==='function') options.clock=()=>performanceApi.now();
    if (typeof window.requestAnimationFrame==='function') options.raf=window.requestAnimationFrame.bind(window);
    if (typeof window.cancelAnimationFrame==='function') options.cancelRaf=window.cancelAnimationFrame.bind(window);
    if (typeof window.setTimeout==='function') options.setTimeout=window.setTimeout.bind(window);
    if (typeof window.clearTimeout==='function') options.clearTimeout=window.clearTimeout.bind(window);
    try { performanceTracker=api.createPerformance(options); }
    catch (_) { setPerformanceStartup({status:'unavailable',reason:'setup-error'}); }
  }
  readRendererPalette();
  initializePerformanceTracker();
  $('language-select').value=language;
  $('language-select').addEventListener('change',event=>setLanguage(event.target.value));
  window.addEventListener('trama-theme-change',event=>{
    abortPerformanceForIntent();
    repaintRendererPalette(event);
  });
  if (window.vis && window.vis.Network && window.vis.DataSet) {
    graphNodes = new window.vis.DataSet(view.nodes.map(n => ({
      id:n.id,label:view.scale?(n.hub?n.label:''):n.label,...nodePosition(n),shape:'dot',size:9+Math.sqrt(n.degree)*3,
      title:element('span','',n.label),borderWidth:1.4,
      color:{background:nodeColor(n),border:nodeColor(n),
        highlight:{background:nodeColor(n),border:rendererPalette.selected},hover:{background:nodeColor(n),border:rendererPalette.selected}},
    })));
    graphEdges = new window.vis.DataSet(view.edges.map(e => ({...e})));
    network = new window.vis.Network($('graph'), {nodes:graphNodes,edges:graphEdges}, {
      autoResize:true,layout:{randomSeed:42},physics:false,
      nodes:{font:{size:13,color:rendererPalette.text,face:'system-ui',strokeWidth:3,strokeColor:rendererPalette.background}},
      edges:{width:1,color:{color:rendererPalette.edge,highlight:rendererPalette.selected,hover:rendererPalette.selected},smooth:false,selectionWidth:2},
      interaction:{hover:true,tooltipDelay:250,keyboard:false,zoomView:true,dragView:true,dragNodes:!view.scale,multiselect:false},
    });
    performanceTracker?.bindRenderer(network);
    network.on('click', event => { if (event.nodes.length) dispatch({type:'select',value:event.nodes[0]},false); });
    network.on('zoom', refreshLabels);
    network.on('afterDrawing', updateCommunityOverlay);
    network.once('afterDrawing', () => {
      if (initialFitPending) fit();
      performanceTracker?.markUIReady();
    });
    for (const event of ['zoom','dragEnd','animationFinished']) network.on(event,rememberCurrentPresentation);
  }
  function fit() {
    abortPerformanceForIntent();
    initialFitPending=false;
    if (!network) return;
    const visible = visibleGraph(view,state).nodes;
    if (!visible.length) return;
    if (view.scale) {
      const rect=$('graph').getBoundingClientRect();
      const bounds=visible.reduce((box,node)=>{
        const position=nodePosition(node), radius=9+Math.sqrt(node.degree)*3;
        box.minX=Math.min(box.minX,position.x-radius);box.maxX=Math.max(box.maxX,position.x+radius);
        box.minY=Math.min(box.minY,position.y-radius);box.maxY=Math.max(box.maxY,position.y+radius);
        return box;
      },{minX:Infinity,maxX:-Infinity,minY:Infinity,maxY:-Infinity});
      const width=Math.max(1,rect.width-96), height=Math.max(1,rect.height-96);
      const scale=Math.min(1.15,width/Math.max(1,bounds.maxX-bounds.minX),height/Math.max(1,bounds.maxY-bounds.minY));
      network.moveTo({position:{x:(bounds.minX+bounds.maxX)/2,y:(bounds.minY+bounds.maxY)/2},scale,animation:false});
    } else {
      network.fit({nodes:visible.map(node=>node.id),animation:false});
      if (network.getScale()>1.15) network.moveTo({scale:1.15,animation:false});
    }
    refreshLabels();
    rememberCurrentPresentation();
  }
  function zoom(factor) {
    abortPerformanceForIntent();
    initialFitPending=false;
    if (network) network.moveTo({scale:Math.max(.15,Math.min(3,network.getScale()*factor)),animation:false});
    refreshLabels();
    rememberCurrentPresentation();
  }
  function nodeButton(node, selected, neighbor, directionCode=null) {
    const button = element('button','node-row'+(view.scale?' atlas-row':'')+(selected?' is-selected':''));
    button.type='button';button.dataset.nodeId=node.id;
    button.setAttribute('aria-pressed',String(selected));
    const detail=neighbor ? (view.scale ? (directionCode?t('connections.direction.'+directionCode):'') : '↗') : String(node.degree);
    button.append(element('i','dot '+node.category),element('span','node-name',labelFor(node)),element('small','',detail));
    button.addEventListener('click',event=>{
      dispatch({type:'select',value:node.id},true);
      if (view.scale && neighbor && event.detail===0 && state.selected===node.id) {
        const row=Array.from($('node-list').querySelectorAll('button')).find(item=>item.dataset.nodeId===node.id);
        if (row) {
          row.focus({preventScroll:true});
          row.scrollIntoView({block:'nearest',inline:'nearest',behavior:'auto'});
          rememberCurrentPresentation();
        }
      }
    });
    return button;
  }
  function countLabel(count, singular) {
    return t('count.'+singular,{count});
  }
  function renderPath(current, path, direction) {
    const selected = current.nodes.find(node=>node.id===state.selected);
    $('use-selected-start').disabled=!selected;$('use-selected-end').disabled=!selected;
    $('path-selected-hint').textContent=selected ? t('path.selected_hint.selected',{label:labelFor(selected)})
      : current.nodes.length ? t('path.selected_hint.initial')
      : t('path.selected_hint.no_pages');
    for (const [id, value] of [['path-start',state.pathStart],['path-end',state.pathEnd]]) {
      const placeholder = element('option','',current.nodes.length?t('path.placeholder.choose'):t('path.placeholder.no_pages'));
      placeholder.value='';
      $(id).replaceChildren(placeholder,...current.nodes.map(node=>{
        const option=element('option','',labelFor(node));option.value=node.id;return option;
      }));
      $(id).value=value || '';$(id).disabled=!current.nodes.length;
    }
    $('clear-path').disabled=!state.pathStart && !state.pathEnd;
    $('path-scope').textContent=state.scope==='connections'
      ? t('path.scope.focused') : t('path.scope.filtered');
    let result=t('path.result.choose'), summary=t('path.summary.choose_two');
    if (!current.nodes.length) {
      result=t('path.result.no_pages');summary=t('path.summary.no_pages');
    } else if (path.status==='found') {
      result=path.edgeIds.length
        ? t('path.result.shortest',{links:countLabel(path.edgeIds.length,'link')})
        : t('path.result.same');
      summary=t('path.summary.found',{
        links:countLabel(path.edgeIds.length,'link'),pages:countLabel(path.nodeIds.length,'page'),
      });
    } else if (path.status==='unreachable') {
      result=t(state.scope==='connections'?'path.result.unreachable.focused':'path.result.unreachable.all');
      summary=t('path.summary.no_path');
    } else if (state.pathStart || state.pathEnd) {
      result=t(state.pathStart?'path.result.choose_end':'path.result.choose_start');
      summary=t('path.summary.choose_one_more');
    }
    $('path-summary').textContent=summary;$('path-result').textContent=result;
    $('path-steps').replaceChildren(...path.nodeIds.map((id,index)=>{
      const label=labelFor(byId.get(id));
      const previousId=path.nodeIds[index-1];
      const code=direction && index ? direction(previousId,id) : null;
      if (!code) return element('li','',label);
      const previous=labelFor(byId.get(previousId));
      let relation;
      if (code==='outgoing') relation=t('path.step.link',{source:previous,target:label});
      else if (code==='incoming') relation=t('path.step.link',{source:label,target:previous});
      else if (code==='mutual') relation=t('path.step.mutual',{left:previous,right:label});
      return element('li','',relation ? label+' — '+relation : label);
    }));
    $('path-steps').hidden=path.status!=='found';
  }
  function render() {
    const current = visibleGraph(view,state);
    const direction = view.scale ? linkDirectionIn(current) : null;
    const previousLabels=displayLabels;
    displayLabels=view.scale ? displayLabelsIn(current) : new Map();
    const path = shortestPath(current,state.pathStart,state.pathEnd);
    const pathNodes = new Set(path.nodeIds), pathEdges = new Set(path.edgeIds);
    renderPath(current,path,direction);
    updateCommunityOverlay();
    const ids = new Set(current.nodes.map(n=>n.id));
    const focused = document.activeElement && (document.activeElement.dataset.nodeId
      || (document.activeElement.id === 'start-exploring' ? state.selected : null));
    $('history-back').disabled=history.index===0;
    $('history-forward').disabled=history.index===history.entries.length-1;
    $('history-position').textContent=t('history.position.text',{
      current:history.index+1,total:history.entries.length,
    });
    $('history-position').setAttribute('aria-label',t('history.position.aria',{
      current:history.index+1,total:history.entries.length,
    }));
    $('node-count').textContent=current.nodes.length;$('edge-count').textContent=current.edges.length;
    $('list-count').textContent=countLabel(current.nodes.length,'node');
    $('view-title').textContent=t(view.scale?'graph.title.atlas':{
      all:'graph.title.all',work:'graph.title.work',personal:'graph.title.personal',
    }[state.context]);
    $('empty').hidden=current.nodes.length!==0;
    $('search').value=state.query;
    document.querySelectorAll('[data-context]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.context===state.context)));
    document.querySelectorAll('[data-category]').forEach(b=>{b.checked=state.categories.includes(b.dataset.category);});
    const lastPage=Math.max(0,Math.ceil(current.nodes.length/pageSize)-1);
    listPage=Math.min(listPage,lastPage);
    const shown=view.scale?current.nodes.slice(listPage*pageSize,(listPage+1)*pageSize):current.nodes;
    $('node-list').replaceChildren(...shown.map(n=>nodeButton(n,n.id===state.selected,false)));
    if (view.scale) {
      $('list-previous').disabled=listPage===0;
      $('list-next').disabled=listPage===lastPage;
      $('list-position').textContent=current.nodes.length
        ? t('list.position',{
          first:listPage*pageSize+1,
          last:Math.min((listPage+1)*pageSize,current.nodes.length),
          total:current.nodes.length,
        }) : t('list.position.empty');
    }
    if (!current.nodes.length) $('node-list').append(element('p','no-neighbors',t('list.no_results')));
    if (network) {
      graphNodes.update(view.nodes.map(n=>{
        const onPath=pathNodes.has(n.id), color=nodeColor(n);
        const previousLabel=previousLabels.get(n.id) ?? n.label;
        const title=view.scale && previousLabel!==labelFor(n) ? {title:element('span','',labelFor(n))} : {};
        return {id:n.id,hidden:!ids.has(n.id),label:nodeLabel(n,pathNodes),borderWidth:onPath?3:1.4,
          ...title,
          font:{size:labelFont(),color:onPath?rendererPalette.path:rendererPalette.text},
          color:{background:color,border:onPath?rendererPalette.path:color,
            highlight:{background:color,border:rendererPalette.selected},
            hover:{background:color,border:rendererPalette.selected}}};
      }));
      graphEdges.update(view.edges.map(e=>{
        const onPath=pathEdges.has(e.id);
        return {id:e.id,hidden:!ids.has(e.from)||!ids.has(e.to)||!edgesVisible,width:onPath?3:1,
          color:{color:onPath?rendererPalette.path:rendererPalette.edge,
            highlight:rendererPalette.selected,hover:rendererPalette.selected,
            opacity:view.scale?edgeOpacity:1}};
      }));
      if (state.selected) network.selectNodes([state.selected]);else network.unselectAll();
    }
    const node = byId.get(state.selected);
    $('focus-connections').disabled=!node;
    $('focus-connections').setAttribute('aria-pressed',String(state.scope==='connections'));
    $('show-all').disabled=state.scope!=='connections';
    $('scope-description').textContent=!node
      ? (current.nodes.length?t('scope.description.initial'):t('scope.description.none'))
      : state.scope==='connections'?t('scope.description.connections',{label:labelFor(node)})
        : t('scope.description.all');
    $('inspector-empty').hidden=Boolean(node);$('details').hidden=!node;
    const suggestion=suggestedNode(view,state);
    $('start-exploring').disabled=!suggestion;
    $('start-exploring').dataset.suggested=suggestion?suggestion.id:'';
    $('start-exploring').textContent=suggestion
      ? t('inspector.empty.start',{label:labelFor(suggestion)})
      : t('inspector.empty.change_filters');
    if (suggestion) $('start-exploring').append(element('span','','→'));
    if (node) {
      const group=communityById.get(node.communityId);
      $('node-community').textContent=group
        ? t('community.name',{index:group.index+1})+(node.hub?t('community.hub'):'') : '';
      $('node-label').textContent=labelFor(node);
      $('node-description').textContent=node.description ?? t('node.description.missing');
      $('node-category').textContent=view.scale
        ? t(node.materialized===false?'node.category.missing':'node.category.page')
        : categoryLabel(node.category);
      $('node-category').style.color=categoryColor(node.category);
      $('node-spaces').replaceChildren(...node.spaces.map(space=>element('span','',
        t(space==='work'?'node.space.work':'node.space.personal'))));
      const adjacent = neighbors(current,node.id);
      $('neighbor-count').textContent=adjacent.length;
      $('neighbors').replaceChildren(...adjacent.map(id=>nodeButton(byId.get(id),false,true,direction?.(node.id,id))));
      if (!adjacent.length) $('neighbors').append(element('p','no-neighbors',
        t(state.scope==='connections'?'connections.none.focused':'connections.none.filtered')));
    }
    $('status').textContent=t('status.summary',{
      nodes:countLabel(current.nodes.length,'node'),
      links:countLabel(current.edges.length,'link'),
      selection:node?t('status.selected',{label:labelFor(node)}):'',
      step:history.index+1,total:history.entries.length,
      scope:t(state.scope==='connections'?'status.scope.focused':'status.scope.all'),
    });
    if (focused && ids.has(focused)) {
      const button = Array.from($('node-list').querySelectorAll('button')).find(b=>b.dataset.nodeId===focused);
      if (button) button.focus({preventScroll:true});
    }
  }
  function dispatch(action, focus) {
    abortPerformanceForIntent();
    const focusedControl = document.activeElement && document.activeElement.id;
    const captured = rememberPresentation(history,capturePresentation());
    const next = reduceHistory(view,captured,action);
    const reselecting = focus && action.type === 'select' && action.value === state.selected;
    history=captured;
    if (next === captured && !reselecting) return;
    const traveling = action.type === 'back' || action.type === 'forward';
    const restoring = traveling || (action.type === 'search' && next.index < captured.index);
    const destination = restoring ? historyPresentation(next) : null;
    initialFitPending=false;presenting=true;
    history=next;state=historyState(history);
    if (view.scale) {
      if (['search','context','category','scope','reset'].includes(action.type)) listPage=0;
      if (state.selected && (action.type==='select' || traveling
        || ['search','context','category','scope','reset'].includes(action.type))) {
        const index=visibleGraph(view,state).nodes.findIndex(node=>node.id===state.selected);
        if (index>=0) listPage=Math.floor(index/pageSize);
      }
    }
    render();
    const pathAction = ['path-start','path-end','clear-path'].includes(action.type);
    if (!destination && !pathAction && state.scope === 'connections') {
      fit();
    } else if (!destination && !pathAction) {
      if ((focus || traveling) && state.selected && network) network.focus(state.selected,{scale:Math.max(.85,network.getScale()),animation:false});
      if ((traveling && !state.selected) || ['context','category','reset','scope'].includes(action.type)) fit();
    }
    if (focusedControl === 'show-all' && $('show-all').disabled) {
      ($('focus-connections').disabled ? $('reset') : $('focus-connections')).focus({preventScroll:true});
    }
    if (focusedControl === 'clear-path' && $('clear-path').disabled) {
      ($('path-start').disabled ? $('reset') : $('path-start')).focus({preventScroll:true});
    }
    if (traveling && ['history-back','history-forward'].includes(focusedControl) && $(focusedControl).disabled) {
      const opposite = $(focusedControl === 'history-back' ? 'history-forward' : 'history-back');
      (opposite.disabled ? $('reset') : opposite).focus({preventScroll:true});
    }
    if (destination) {
      if (!destination.camera) fit();
      restorePresentation(destination);
    }
    refreshLabels();
    presenting=false;rememberCurrentPresentation();
  }
  document.addEventListener('scroll',rememberCurrentPresentation,true);
  function applySpacing(value) {
    abortPerformanceForIntent();
    if (!['compact','balanced','spread'].includes(value)) return;
    const changed=view.nodes.some(node=>{
      const before=nodePosition(node), after=nodePosition(node,value);
      return before.x!==after.x || before.y!==after.y;
    });
    spacing=value;
    if (!changed) return;
    history={...history,presentations:history.presentations.map(snapshot=>snapshot?{...snapshot,camera:null}:null)};
    if (graphNodes) graphNodes.update(view.nodes.map(n=>({id:n.id,...nodePosition(n)})));
    fit();
  }
  $('group-spacing').addEventListener('change',event=>applySpacing(event.target.value));
  function renderAppearance() { abortPerformanceForIntent();const snapshot=capturePresentation();render();restorePresentation(snapshot); }
  $('label-mode').addEventListener('change',event=>{labelMode=event.target.value==='selected'?'selected':'hubs';renderAppearance();});
  $('edge-visibility').addEventListener('change',event=>{edgesVisible=event.target.checked;renderAppearance();});
  $('edge-opacity').addEventListener('input',event=>{edgeOpacity=Math.max(.1,Math.min(1,Number(event.target.value)||.6));renderAppearance();});
  $('reset-appearance').addEventListener('click',()=>{
    $('group-spacing').value='balanced';$('label-mode').value='hubs';
    $('edge-visibility').checked=true;$('edge-opacity').value='0.6';
    labelMode='hubs';edgesVisible=true;edgeOpacity=.6;
    applySpacing('balanced');renderAppearance();
  });
  $('search').addEventListener('input',event=>dispatch({type:'search',value:event.target.value},false));
  document.querySelectorAll('[data-context]').forEach(b=>b.addEventListener('click',()=>dispatch({type:'context',value:b.dataset.context},false)));
  document.querySelectorAll('[data-category]').forEach(b=>b.addEventListener('change',()=>dispatch({type:'category',value:b.dataset.category},false)));
  $('focus-connections').addEventListener('click',()=>dispatch({type:'scope',value:'connections'},false));
  $('show-all').addEventListener('click',()=>dispatch({type:'scope',value:'all'},false));
  for (const id of ['path-start','path-end']) {
    $(id).addEventListener('change',event=>dispatch({type:id,value:event.target.value || null},false));
  }
  for (const [id, type] of [['use-selected-start','path-start'],['use-selected-end','path-end']]) {
    $(id).addEventListener('click',()=>dispatch({type,value:state.selected},false));
  }
  $('clear-path').addEventListener('click',()=>dispatch({type:'clear-path'},false));
  $('history-back').addEventListener('click',()=>dispatch({type:'back'},false));
  $('history-forward').addEventListener('click',()=>dispatch({type:'forward'},false));
  $('reset').addEventListener('click',()=>dispatch({type:'reset'},false));
  $('list-previous').addEventListener('click',()=>{if(listPage>0){listPage--;render();}});
  $('list-next').addEventListener('click',()=>{
    if ((listPage+1)*pageSize<visibleGraph(view,state).nodes.length){listPage++;render();}
  });
  $('start-exploring').addEventListener('click',()=>dispatch({type:'select',value:$('start-exploring').dataset.suggested},true));
  $('zoom-in').addEventListener('click',()=>zoom(1.25));$('zoom-out').addEventListener('click',()=>zoom(.8));$('fit').addEventListener('click',fit);
  $('performance-run').addEventListener('click',runPerformanceMeasurement);
  $('performance-stop').addEventListener('click',()=>{
    if (!activePerformance) return;
    activePerformance.stopRequested=true;
    performanceTracker?.cancel();
  });
  $('credits-open').addEventListener('click',()=>$('credits').showModal());
  $('credits-close').addEventListener('click',()=>$('credits').close());
  document.documentElement.lang=language;
  applyStaticTranslations();
  renderSourceHeader();
  renderCommunityLegend();
  render();
  renderPerformanceStartup();
  if (view.scale && !network) performanceTracker?.markUIReady();
})();
