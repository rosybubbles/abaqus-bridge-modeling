/* ABAQUS Bridge Atlas — interactive 3D knowledge graph. */
(function () {
  'use strict';

  const REPO_URL = 'https://github.com/';
  const $ = (s, root) => (root || document).querySelector(s);
  const $$ = (s, root) => Array.from((root || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const UI = {
    en: {
      brandSub: 'Modelling knowledge graph', searchPlaceholder: 'Search sources, concepts, rules…',
      github: 'GitHub', eyebrow: 'Knowledge atlas · v1.0',
      heroTitle: 'Build bridges the way they behave.',
      heroLede: 'A provenance-grounded map of ABAQUS bridge modelling: real sources, element choices, sections, materials, bearings, mesh, loads and verification rules.',
      statSources: 'Sources', statZh: 'Chinese', statConcepts: 'Concepts', statRules: 'Rules', statArchetypes: 'Archetypes', statEdges: 'Links',
      filters: 'Layers', toggleAll: 'All on', legend: 'Concept colours',
      footNote: 'Metadata-only corpus. Every node links back to its source.', downloadGraph: 'Graph JSON', userGuide: 'User guide',
      tabInspector: 'Inspector', tabLibrary: 'Library', tabAbout: 'About',
      emptyTitle: 'Select a node to inspect',
      emptyBody: 'Click any glowing node in the graph, or search for a bridge type, element, material, bearing, analysis procedure or source.',
      quickCable: 'Cable-stayed', quickBox: 'Box girder', quickCDP: 'Concrete damage', quickBearing: 'Bearings',
      libraryTitle: 'Source library', librarySearch: 'Filter by title, author, venue, year…',
      allLanguages: 'All languages', otherLanguages: 'Other', allTypes: 'All types', typeManual: 'Manual', typeRepo: 'Repository', typeOther: 'Other',
      prev: '← Prev', next: 'Next →', resetView: 'Reset view', toggleRotate: 'Toggle rotation', toggleLabels: 'Toggle labels',
      focusSelected: 'Focus selected', loadingTitle: 'Assembling the atlas', loadingBody: '1,514 nodes · 7,599 links', info: 'Info',
      sourceFilterAll: 'All sources', sourceFilterManual: 'Manuals', sourceFilterRepo: 'Repositories', sourceFilterZh: 'Chinese',
      layerSources: 'Sources', layerConcepts: 'Concepts', layerRules: 'Rules', layerArchetypes: 'Archetypes',
      type_bridge_type: 'Bridge type', type_element: 'Element', type_section: 'Section', type_material: 'Material', type_constraint: 'Constraint',
      type_mesh: 'Mesh', type_analysis: 'Analysis', type_load: 'Load', type_output: 'Output', type_workflow: 'Workflow', type_pitfall: 'Pitfall',
      source_article: 'Journal article', source_conference: 'Conference paper', source_dissertation: 'Thesis', source_book: 'Book chapter',
      source_preprint: 'Preprint', source_report: 'Report', source_manual: 'Manual', source_repository: 'Repository', source_other: 'Other',
      severity_critical: 'Critical', severity_high: 'High', severity_medium: 'Medium',
      conceptBadge: 'Concept', ruleBadge: 'Rule', archetypeBadge: 'Archetype', sourceBadge: 'Source',
      abaqusKeywords: 'Abaqus keywords', bestFor: 'Best for', avoid: 'Avoid', checks: 'Checks', relatedConcepts: 'Related concepts',
      sources: 'Sources', source: 'Source', authors: 'Authors', year: 'Year', venue: 'Venue', doi: 'DOI', url: 'URL', language: 'Language',
      citedBy: 'Citations', openAccess: 'Open access', abstract: 'Abstract', openSource: 'Open source', focus: 'Focus', copyId: 'Copy ID',
      copied: 'Copied', spanRange: 'Span range', generator: 'Generator', idealization: 'Idealization', limitations: 'Limitations',
      keyChecks: 'Key checks', noGenerator: 'No parametric generator; use the playbook and templates.', linkedSources: 'Linked sources',
      sourceLibrary: 'Source library', allSources: 'All sources', more: 'more', typeLabel: 'Type', idLabel: 'ID', details: 'Details',
      aboutTitle: 'How this atlas is built',
      aboutBody: 'The atlas links a metadata-only corpus of ABAQUS bridge modelling literature to a bilingual concept graph, modelling rules and bridge archetypes. It is designed to ground model generation in real practice, not in invented commands.',
      aboutCorpus: 'Corpus', aboutGraph: 'Graph', aboutMethod: 'Method', aboutLimits: 'Limits',
      aboutMethodText: 'Scholarly records were collected from OpenAlex with deterministic relevance filters. Official Abaqus 2024 documentation entries and public GitHub repositories were added with explicit provenance. Abstracts are from the cited services; no source metadata was fabricated.',
      aboutLimitText: 'This is a modelling aid, not a validated solver. Generated decks must be checked in the target Abaqus release; nonlinear concrete, contact, cable slack and version-dependent options require engineering review.',
      openGraph: 'Open graph.json', openSources: 'Open sources.json', openGuide: 'Open user guide',
      langName: 'English', allOn: 'All on', allOff: 'All off', noResults: 'No matching nodes', close: 'Close',
      visible: 'visible', loadingError: 'Could not load the graph data. Serve this folder over HTTP (python -m http.server) rather than opening index.html directly.'
    },
    zh: {
      brandSub: '桥梁建模知识图谱', searchPlaceholder: '搜索资料、概念、规则…',
      github: 'GitHub', eyebrow: '知识图谱 · v1.0',
      heroTitle: '让桥梁模型按真实受力方式建立。',
      heroLede: '以真实资料为证据的 ABAQUS 桥梁建模图谱：桥型、单元、截面、材料、支座、网格、荷载与验证规则。',
      statSources: '资料', statZh: '中文', statConcepts: '概念', statRules: '规则', statArchetypes: '桥型原型', statEdges: '连线',
      filters: '图层', toggleAll: '全部开启', legend: '概念配色',
      footNote: '仅含元数据与摘要的语料；每个节点均可回溯到来源。', downloadGraph: '图谱 JSON', userGuide: '使用说明',
      tabInspector: '详情', tabLibrary: '资料库', tabAbout: '关于',
      emptyTitle: '选择一个节点查看详情',
      emptyBody: '点击图中任意发光节点，或搜索桥型、单元、材料、支座、分析类型或资料。',
      quickCable: '斜拉桥', quickBox: '箱梁', quickCDP: '混凝土损伤', quickBearing: '支座',
      libraryTitle: '资料库', librarySearch: '按标题、作者、期刊、年份筛选…',
      allLanguages: '全部语言', otherLanguages: '其他', allTypes: '全部类型', typeManual: '手册', typeRepo: '代码仓库', typeOther: '其他',
      prev: '← 上一页', next: '下一页 →', resetView: '重置视角', toggleRotate: '自动旋转', toggleLabels: '显示标签',
      focusSelected: '聚焦选中', loadingTitle: '正在装配知识图谱', loadingBody: '1,514 个节点 · 7,599 条连线', info: '信息',
      sourceFilterAll: '全部资料', sourceFilterManual: '手册', sourceFilterRepo: '代码仓库', sourceFilterZh: '中文',
      layerSources: '资料', layerConcepts: '概念', layerRules: '规则', layerArchetypes: '桥型原型',
      type_bridge_type: '桥型', type_element: '单元', type_section: '截面', type_material: '材料', type_constraint: '约束',
      type_mesh: '网格', type_analysis: '分析', type_load: '荷载', type_output: '输出', type_workflow: '流程', type_pitfall: '常见错误',
      source_article: '期刊论文', source_conference: '会议论文', source_dissertation: '学位论文', source_book: '专著章节',
      source_preprint: '预印本', source_report: '报告', source_manual: '官方手册', source_repository: '代码仓库', source_other: '其他',
      severity_critical: '严重', severity_high: '高', severity_medium: '中',
      conceptBadge: '概念', ruleBadge: '规则', archetypeBadge: '桥型原型', sourceBadge: '资料',
      abaqusKeywords: 'Abaqus 关键字', bestFor: '适用场景', avoid: '避免', checks: '检查项', relatedConcepts: '相关概念',
      sources: '资料来源', source: '资料', authors: '作者', year: '年份', venue: '期刊/会议', doi: 'DOI', url: 'URL', language: '语言',
      citedBy: '被引', openAccess: '开放获取', abstract: '摘要', openSource: '打开来源', focus: '聚焦', copyId: '复制编号',
      copied: '已复制', spanRange: '跨径范围', generator: '参数化生成器', idealization: '理想化', limitations: '局限',
      keyChecks: '关键检查', noGenerator: '暂无参数化生成器，请使用建模手册与模板。', linkedSources: '关联资料',
      sourceLibrary: '资料库', allSources: '全部资料', more: '更多', typeLabel: '类型', idLabel: '编号', details: '详细信息',
      aboutTitle: '图谱如何构建',
      aboutBody: '本图谱将仅含元数据与摘要的 ABAQUS 桥梁建模语料，与中英双语概念、建模规则和桥型原型连接起来。目标是让模型生成扎根于真实实践，而不是编造命令。',
      aboutCorpus: '语料', aboutGraph: '图谱', aboutMethod: '方法', aboutLimits: '边界',
      aboutMethodText: '学术记录来自 OpenAlex，并使用确定性的相关性过滤；官方 Abaqus 2024 文档条目与公开 GitHub 仓库均带明确来源标识。摘要来自被引服务，未伪造任何元数据。',
      aboutLimitText: '本图谱是建模辅助工具，不是经过验证的求解器。生成的输入文件必须在目标 Abaqus 版本中试算；混凝土非线性、接触、索松弛与版本相关选项仍需工程复核。',
      openGraph: '打开 graph.json', openSources: '打开 sources.json', openGuide: '打开使用说明',
      langName: '中文', allOn: '全部开启', allOff: '全部关闭', noResults: '未找到匹配节点', close: '关闭',
      visible: '可见', loadingError: '无法加载图谱数据。请通过 HTTP 服务打开本目录（python -m http.server），不要直接双击 index.html。'
    }
  };

  const state = {
    lang: 'en', graph: null, nodes: [], edges: [], nodeById: new Map(), archetypes: {},
    visibleTypes: new Set(['source', 'concept', 'rule', 'archetype']), sourceFilter: 'all',
    selected: null, hovered: null, showLabels: true, rotate: true, tab: 'inspector',
    libraryPage: 1, libraryQuery: '', libraryLang: 'all', libraryType: 'all',
    fullSources: null, fullSourcesPromise: null, labelEls: new Map(), searchIndex: [],
    searchResults: [], searchActive: 0, visibleNodes: [], visibleSet: new Set(), sceneReady: false
  };

  let renderer, scene, camera, controls, world, nodePoints, edgeLines, highlightLines, selectedRing, stars;
  let raycasterProjection = null;
  let pointerDown = null;
  let lastFrame = 0;

  function t(key) { return (UI[state.lang] && UI[state.lang][key]) || UI.en[key] || key; }
  function fmtNum(n) { return new Intl.NumberFormat(state.lang === 'zh' ? 'zh-CN' : 'en-US').format(n || 0); }
  function nodeLabel(n) { return state.lang === 'zh' ? (n.label_zh || n.label_en) : (n.label_en || n.label_zh); }
  function nodeDesc(n) { return state.lang === 'zh' ? (n.desc_zh || n.desc_en) : (n.desc_en || n.desc_zh); }
  function typeLabel(subtype) { return t('type_' + subtype) !== ('type_' + subtype) ? t('type_' + subtype) : subtype; }
  function sourceTypeLabel(subtype) {
    const map = { article: 'source_article', 'conference-paper': 'source_conference', dissertation: 'source_dissertation', 'book-chapter': 'source_book', preprint: 'source_preprint', report: 'source_report', manual: 'source_manual', repository: 'source_repository' };
    return map[subtype] ? t(map[subtype]) : t('source_other');
  }
  function sourceTypeGroup(subtype) {
    if (['article', 'conference-paper', 'dissertation', 'manual', 'repository'].includes(subtype)) return subtype;
    return 'other';
  }
  function severityLabel(s) { return t('severity_' + s) || s; }
  function colorOf(n) { return n.color || '#8fa3bf'; }
  function shortAuthors(a) { if (!a || !a.length) return ''; return a.length > 3 ? a.slice(0, 3).join(', ') + ' et al.' : a.join(', '); }
  function conceptIds(n) { return n.type === 'source' ? (n.topics || []) : (n.related || []); }
  function sourceIds(n) { return n.source_ids || []; }

  // ---------------------------------------------------------------- scene
  function initScene() {
    const canvas = $('#graph');
    if (!window.THREE) throw new Error('Three.js failed to load');
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setClearColor(0x000000, 0);
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 5000);
    camera.position.set(0, 22, 335);
    controls = new THREE.OrbitControls(camera, canvas);
    controls.enableDamping = true;
    controls.dampingFactor = 0.065;
    controls.rotateSpeed = 0.55;
    controls.zoomSpeed = 0.85;
    controls.panSpeed = 0.7;
    controls.minDistance = 28;
    controls.maxDistance = 900;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.32;
    controls.target.set(0, 0, 0);

    world = new THREE.Group();
    scene.add(world);

    // Starfield.
    const starGeo = new THREE.BufferGeometry();
    const starPos = new Float32Array(1500 * 3);
    for (let i = 0; i < 1500; i++) {
      const r = 360 + Math.random() * 1050;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      starPos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      starPos[i * 3 + 1] = r * Math.cos(phi);
      starPos[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
    }
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
    stars = new THREE.Points(starGeo, new THREE.PointsMaterial({
      color: 0x9fc7ff, size: 1.25, sizeAttenuation: true, transparent: true,
      opacity: 0.42, depthWrite: false, blending: THREE.AdditiveBlending
    }));
    scene.add(stars);

    const nodeMaterial = new THREE.ShaderMaterial({
      uniforms: { uPixelRatio: { value: renderer.getPixelRatio() } },
      vertexShader: [
        'attribute float aSize;',
        'attribute vec3 aColor;',
        'varying vec3 vColor;',
        'uniform float uPixelRatio;',
        'void main() {',
        '  vColor = aColor;',
        '  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);',
        '  gl_PointSize = aSize * uPixelRatio * (300.0 / max(1.0, -mvPosition.z));',
        '  gl_Position = projectionMatrix * mvPosition;',
        '}'
      ].join('\n'),
      fragmentShader: [
        'varying vec3 vColor;',
        'void main() {',
        '  vec2 c = gl_PointCoord - vec2(0.5);',
        '  float d = length(c);',
        '  if (d > 0.5) discard;',
        '  float core = smoothstep(0.5, 0.0, d);',
        '  float glow = pow(core, 2.1);',
        '  gl_FragColor = vec4(vColor * (0.55 + 0.9 * core), glow);',
        '}'
      ].join('\n'),
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
    });
    nodePoints = new THREE.Points(new THREE.BufferGeometry(), nodeMaterial);
    nodePoints.frustumCulled = false;
    world.add(nodePoints);

    const edgeMaterial = new THREE.LineBasicMaterial({
      vertexColors: true, transparent: true, opacity: 0.085,
      blending: THREE.AdditiveBlending, depthWrite: false
    });
    edgeLines = new THREE.LineSegments(new THREE.BufferGeometry(), edgeMaterial);
    edgeLines.frustumCulled = false;
    world.add(edgeLines);

    const highlightMaterial = new THREE.LineBasicMaterial({
      color: 0xffd166, transparent: true, opacity: 0.92,
      blending: THREE.AdditiveBlending, depthWrite: false
    });
    highlightLines = new THREE.LineSegments(new THREE.BufferGeometry(), highlightMaterial);
    highlightLines.frustumCulled = false;
    highlightLines.visible = false;
    world.add(highlightLines);

    const ringGeo = new THREE.RingGeometry(0.85, 1.0, 48);
    const ringMat = new THREE.MeshBasicMaterial({
      color: 0xffffff, transparent: true, opacity: 0.95, side: THREE.DoubleSide,
      blending: THREE.AdditiveBlending, depthWrite: false
    });
    selectedRing = new THREE.Mesh(ringGeo, ringMat);
    selectedRing.visible = false;
    world.add(selectedRing);

    window.addEventListener('resize', onResize);
    const canvasEl = $('#graph');
    canvasEl.addEventListener('pointermove', onPointerMove);
    canvasEl.addEventListener('pointerdown', onPointerDown);
    canvasEl.addEventListener('pointerup', onPointerUp);
    canvasEl.addEventListener('pointerleave', onPointerLeave);
    state.sceneReady = true;
    animate();
  }

  function onResize() {
    if (!renderer) return;
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
  }

  function isVisible(n) {
    if (!state.visibleTypes.has(n.type)) return false;
    if (n.type !== 'source') return true;
    if (state.sourceFilter === 'all') return true;
    if (state.sourceFilter === 'manual') return n.subtype === 'manual';
    if (state.sourceFilter === 'repo') return n.subtype === 'repository';
    if (state.sourceFilter === 'zh') return n.language === 'zh';
    return true;
  }

  function rebuildGraph() {
    if (!state.sceneReady) return;
    const vis = state.nodes.filter(isVisible);
    state.visibleNodes = vis;
    state.visibleSet = new Set(vis.map((n) => n.id));
    const pos = new Float32Array(vis.length * 3);
    const col = new Float32Array(vis.length * 3);
    const siz = new Float32Array(vis.length);
    vis.forEach((n, i) => {
      pos[i * 3] = n.x; pos[i * 3 + 1] = n.y; pos[i * 3 + 2] = n.z;
      const c = new THREE.Color(colorOf(n));
      col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
      let size = (n.size || 0.6) * 9.2;
      if (n.type === 'source') size *= (n.subtype === 'manual' ? 1.55 : (n.subtype === 'repository' ? 1.25 : 1.0));
      if (n.type === 'rule') size *= 0.85;
      siz[i] = size;
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('aColor', new THREE.BufferAttribute(col, 3));
    g.setAttribute('aSize', new THREE.BufferAttribute(siz, 1));
    if (nodePoints.geometry) nodePoints.geometry.dispose();
    nodePoints.geometry = g;

    // Draw the knowledge core by default. Source-to-concept links appear when a
    // node is selected, keeping the 1,265-source halo readable.
    const edges = state.edges.filter((e) => {
      if (!state.visibleSet.has(e.source) || !state.visibleSet.has(e.target)) return false;
      const a = state.nodeById.get(e.source), b = state.nodeById.get(e.target);
      return a && b && a.type !== 'source' && b.type !== 'source';
    });
    const epos = new Float32Array(edges.length * 6);
    const ecol = new Float32Array(edges.length * 6);
    const tmp = new THREE.Color();
    edges.forEach((e, i) => {
      const a = state.nodeById.get(e.source), b = state.nodeById.get(e.target);
      if (!a || !b) return;
      epos[i * 6] = a.x; epos[i * 6 + 1] = a.y; epos[i * 6 + 2] = a.z;
      epos[i * 6 + 3] = b.x; epos[i * 6 + 4] = b.y; epos[i * 6 + 5] = b.z;
      const ca = new THREE.Color(colorOf(a)), cb = new THREE.Color(colorOf(b));
      tmp.copy(ca).lerp(cb, 0.35).multiplyScalar(0.62);
      ecol[i * 6] = tmp.r; ecol[i * 6 + 1] = tmp.g; ecol[i * 6 + 2] = tmp.b;
      ecol[i * 6 + 3] = tmp.r; ecol[i * 6 + 4] = tmp.g; ecol[i * 6 + 5] = tmp.b;
    });
    const eg = new THREE.BufferGeometry();
    eg.setAttribute('position', new THREE.BufferAttribute(epos, 3));
    eg.setAttribute('color', new THREE.BufferAttribute(ecol, 3));
    if (edgeLines.geometry) edgeLines.geometry.dispose();
    edgeLines.geometry = eg;
    edgeLines.material.opacity = state.visibleTypes.has('source') ? 0.085 : 0.26;

    syncLabels();
    updateSelectionVisuals();
    updateFilterCounts();
  }

  function updateSelectionVisuals() {
    if (!state.sceneReady) return;
    const n = state.selected ? state.nodeById.get(state.selected) : null;
    if (!n || !state.visibleSet.has(n.id)) {
      selectedRing.visible = false;
      highlightLines.visible = false;
      return;
    }
    selectedRing.visible = true;
    selectedRing.position.set(n.x, n.y, n.z);
    selectedRing.material.color.set(n.type === 'rule' ? 0xffffff : colorOf(n));
    const epos = [];
    for (const e of state.edges) {
      if (e.source === n.id || e.target === n.id) {
        if (n.type !== 'source' && e.kind === 'mentions') continue;
        const a = state.nodeById.get(e.source), b = state.nodeById.get(e.target);
        if (a && b && state.visibleSet.has(a.id) && state.visibleSet.has(b.id)) {
          epos.push(a.x, a.y, a.z, b.x, b.y, b.z);
        }
      }
    }
    const hg = new THREE.BufferGeometry();
    hg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(epos), 3));
    if (highlightLines.geometry) highlightLines.geometry.dispose();
    highlightLines.geometry = hg;
    highlightLines.visible = epos.length > 0;
  }

  // --------------------------------------------------------------- labels
  function syncLabels() {
    const container = $('#labels');
    container.innerHTML = '';
    state.labelEls = new Map();
    const base = state.nodes.filter((n) => state.visibleSet.has(n.id) && n.type === 'concept' && n.subtype === 'bridge_type');
    const selected = state.selected ? state.nodeById.get(state.selected) : null;
    const list = base.slice();
    if (selected && !list.some((n) => n.id === selected.id)) list.push(selected);
    for (const n of list) {
      const el = document.createElement('div');
      el.className = 'node-label' + (n.type === 'archetype' ? ' archetype' : '');
      el.textContent = nodeLabel(n);
      el.dataset.id = n.id;
      container.appendChild(el);
      state.labelEls.set(n.id, el);
    }
  }

  function positionLabels() {
    if (!state.showLabels || !state.labelEls.size) return;
    const w = window.innerWidth, h = window.innerHeight;
    const v = new THREE.Vector3();
    for (const [id, el] of state.labelEls) {
      const n = state.nodeById.get(id);
      if (!n || !state.visibleSet.has(n.id)) { el.style.opacity = '0'; continue; }
      v.set(n.x, n.y, n.z).project(camera);
      if (v.z > 1 || v.x < -1.15 || v.x > 1.15 || v.y < -1.15 || v.y > 1.15) { el.style.opacity = '0'; continue; }
      const x = (v.x * 0.5 + 0.5) * w;
      const y = (-v.y * 0.5 + 0.5) * h;
      el.style.opacity = id === state.selected ? '1' : '0.92';
      el.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -115%)`;
    }
  }

  function projectNode(n) {
    const v = new THREE.Vector3(n.x, n.y, n.z).project(camera);
    if (v.z > 1) return null;
    return { x: (v.x * 0.5 + 0.5) * window.innerWidth, y: (-v.y * 0.5 + 0.5) * window.innerHeight };
  }

  // --------------------------------------------------------------- picking
  function pickNode(clientX, clientY) {
    let best = null, bestD = Infinity;
    for (const n of state.visibleNodes) {
      const p = projectNode(n);
      if (!p) continue;
      const dx = p.x - clientX, dy = p.y - clientY;
      const d2 = dx * dx + dy * dy;
      const th = n.type === 'source' ? 9.5 : (n.type === 'rule' ? 10 : 15);
      if (d2 <= th * th && d2 < bestD) { bestD = d2; best = n; }
    }
    return best;
  }

  function onPointerMove(ev) {
    if (!state.sceneReady) return;
    const n = pickNode(ev.clientX, ev.clientY);
    state.hovered = n ? n.id : null;
    $('#graph').style.cursor = n ? 'pointer' : 'grab';
    if (n) {
      const tip = $('#tooltip');
      let meta = '';
      if (n.type === 'source') meta = `${n.year || ''} · ${n.venue || ''}`;
      else if (n.type === 'concept') meta = `${typeLabel(n.subtype)} · ${n.id}`;
      else if (n.type === 'rule') meta = `${severityLabel(n.severity)} · ${n.id}`;
      else meta = `${n.span_range || ''} · ${n.id}`;
      tip.innerHTML = `<strong>${esc(nodeLabel(n))}</strong><span>${esc(meta)}</span>`;
      tip.style.left = Math.min(ev.clientX + 16, window.innerWidth - 310) + 'px';
      tip.style.top = Math.min(ev.clientY + 16, window.innerHeight - 80) + 'px';
      tip.classList.add('show');
    } else {
      $('#tooltip').classList.remove('show');
    }
  }

  function onPointerLeave() {
    state.hovered = null;
    $('#tooltip').classList.remove('show');
  }

  function onPointerDown(ev) {
    pointerDown = { x: ev.clientX, y: ev.clientY };
  }

  function onPointerUp(ev) {
    if (!pointerDown) return;
    const moved = Math.hypot(ev.clientX - pointerDown.x, ev.clientY - pointerDown.y);
    pointerDown = null;
    if (moved > 6) return;
    const n = pickNode(ev.clientX, ev.clientY);
    if (n) selectNode(n.id, { focus: false });
  }

  // --------------------------------------------------------------- animation
  function animate(time) {
    requestAnimationFrame(animate);
    if (!state.sceneReady) return;
    const dt = time ? Math.min(50, time - lastFrame) : 16;
    lastFrame = time || 0;
    controls.update();
    if (selectedRing.visible) {
      selectedRing.quaternion.copy(camera.quaternion);
      const sel = state.selected ? state.nodeById.get(state.selected) : null;
      const dist = camera.position.distanceTo(selectedRing.position);
      selectedRing.scale.setScalar(dist * (sel && sel.type === 'source' ? 0.010 : 0.0135));
    }
    if (state.rotate) stars.rotation.y += 0.00003 * dt;
    positionLabels();
    renderer.render(scene, camera);
  }

  // --------------------------------------------------------------- UI
  function applyI18n() {
    $$('[data-i18n]').forEach((el) => { const k = el.dataset.i18n; if (UI[state.lang][k]) el.textContent = UI[state.lang][k]; });
    $$('[data-i18n-placeholder]').forEach((el) => { const k = el.dataset.i18nPlaceholder; if (UI[state.lang][k]) el.placeholder = UI[state.lang][k]; });
    $$('[data-i18n-title]').forEach((el) => { const k = el.dataset.i18nTitle; if (UI[state.lang][k]) el.title = UI[state.lang][k]; });
    $('#langEn').classList.toggle('lang-active', state.lang === 'en');
    $('#langZh').classList.toggle('lang-active', state.lang === 'zh');
    document.documentElement.lang = state.lang === 'zh' ? 'zh-CN' : 'en';
  }

  function setLang(lang) {
    state.lang = lang === 'zh' ? 'zh' : 'en';
    try { localStorage.setItem('abaqus-atlas-lang', state.lang); } catch (e) { /* ignore */ }
    applyI18n();
    buildFilters();
    buildLegend();
    renderInspector();
    renderLibrary();
    renderAbout();
    syncLabels();
    updateStats();
    updateHash();
  }

  function updateStats() {
    const s = state.graph.stats;
    $('#statSources').textContent = fmtNum(s.sources);
    $('#statZh').textContent = fmtNum(s.chinese_sources);
    $('#statConcepts').textContent = fmtNum(s.concepts);
    $('#statRules').textContent = fmtNum(s.rules);
    $('#statArchetypes').textContent = fmtNum(s.archetypes);
    $('#statEdges').textContent = fmtNum(s.edges);
  }

  function buildFilters() {
    const counts = { source: 0, concept: 0, rule: 0, archetype: 0 };
    for (const n of state.nodes) counts[n.type] = (counts[n.type] || 0) + 1;
    const container = $('#typeFilters');
    container.innerHTML = '';
    const items = [
      ['source', 'layerSources', '#8fa3bf'], ['concept', 'layerConcepts', '#4ecdc4'],
      ['rule', 'layerRules', '#ffffff'], ['archetype', 'layerArchetypes', '#ffd166']
    ];
    for (const [type, key, color] of items) {
      const b = document.createElement('button');
      b.className = 'chip' + (state.visibleTypes.has(type) ? ' active' : '');
      b.innerHTML = `<span class="dot" style="background:${color}"></span>${esc(t(key))}<span class="count">${fmtNum(counts[type])}</span>`;
      b.addEventListener('click', () => {
        if (state.visibleTypes.has(type)) state.visibleTypes.delete(type); else state.visibleTypes.add(type);
        if (state.selected && !state.visibleTypes.has(state.nodeById.get(state.selected).type)) clearSelection();
        rebuildGraph();
        buildFilters();
      });
      container.appendChild(b);
    }
    const sub = $('#sourceFilters');
    sub.innerHTML = '';
    const srcItems = [['all', 'sourceFilterAll'], ['manual', 'sourceFilterManual'], ['repo', 'sourceFilterRepo'], ['zh', 'sourceFilterZh']];
    for (const [key, labelKey] of srcItems) {
      const b = document.createElement('button');
      b.className = 'chip' + (state.sourceFilter === key ? ' active' : '');
      b.textContent = t(labelKey);
      b.addEventListener('click', () => {
        state.sourceFilter = key;
        if (!state.visibleTypes.has('source')) state.visibleTypes.add('source');
        if (state.selected) {
          const n = state.nodeById.get(state.selected);
          if (n && n.type === 'source' && !isVisible(n)) clearSelection();
        }
        rebuildGraph();
        buildFilters();
      });
      sub.appendChild(b);
    }
  }

  function updateFilterCounts() {
    // Kept for future dynamic counts; the chips are rebuilt after filter changes.
  }

  function buildLegend() {
    const container = $('#legend');
    if (!container || !state.graph) return;
    container.innerHTML = '';
    const types = ['bridge_type', 'element', 'section', 'material', 'constraint', 'mesh', 'analysis', 'load', 'output', 'workflow', 'pitfall'];
    for (const type of types) {
      const d = document.createElement('div');
      d.className = 'legend-item';
      d.innerHTML = `<span class="dot" style="background:${state.graph.concept_colors[type] || '#fff'}"></span><span>${esc(typeLabel(type))}</span>`;
      container.appendChild(d);
    }
  }

  // --------------------------------------------------------------- search
  function buildSearchIndex() {
    state.searchIndex = state.nodes.map((n) => {
      const text = [
        n.id, n.label_en, n.label_zh, n.desc_en, n.desc_zh, n.venue, n.subtype,
        (n.tags || []).join(' '), (n.authors || []).join(' '), n.year
      ].join(' ').toLowerCase();
      return { node: n, text };
    });
  }

  function searchNodes(query) {
    const q = query.trim().toLowerCase();
    if (!q) return [];
    const tokens = q.split(/\s+/).filter(Boolean);
    const out = [];
    for (const entry of state.searchIndex) {
      const n = entry.node;
      const label = (nodeLabel(n) + ' ' + (n.label_en || '') + ' ' + (n.label_zh || '')).toLowerCase();
      let score = 0;
      if (n.id.toLowerCase() === q) score += 200;
      if (label.startsWith(q)) score += 90;
      if (label.includes(q)) score += 55;
      if (tokens.every((tk) => entry.text.includes(tk))) score += 24;
      if ((n.tags || []).some((tg) => String(tg).toLowerCase().includes(q))) score += 18;
      if (n.type === 'source' && String(n.year) === q) score += 30;
      if (score > 0) out.push({ n, score });
    }
    out.sort((a, b) => b.score - a.score || (b.n.type === 'source' ? 1 : -1));
    return out.slice(0, 9).map((x) => x.n);
  }

  function renderSearchResults() {
    const box = $('#searchResults');
    const q = $('#search').value.trim();
    if (!q) { box.hidden = true; box.innerHTML = ''; state.searchResults = []; return; }
    const results = searchNodes(q);
    state.searchResults = results;
    state.searchActive = 0;
    if (!results.length) {
      box.innerHTML = `<div class="search-empty">${esc(t('noResults'))}</div>`;
      box.hidden = false;
      return;
    }
    box.innerHTML = results.map((n, i) => {
      const meta = n.type === 'source' ? `${n.year || ''} · ${n.venue || sourceTypeLabel(n.subtype)}` : (n.type === 'concept' ? typeLabel(n.subtype) : (n.type === 'rule' ? severityLabel(n.severity) : t('archetypeBadge')));
      return `<div class="search-item" data-id="${esc(n.id)}" data-index="${i}"><span class="s-dot" style="background:${colorOf(n)}"></span><div class="s-main"><div class="s-title">${esc(nodeLabel(n))}</div><div class="s-meta">${esc(n.id)} · ${esc(meta)}</div></div></div>`;
    }).join('');
    box.hidden = false;
    $$('.search-item', box).forEach((el) => {
      el.addEventListener('click', () => { chooseSearch(el.dataset.id); });
    });
  }

  function chooseSearch(id) {
    $('#searchResults').hidden = true;
    $('#search').value = '';
    selectNode(id, { focus: true, switchTab: true });
  }

  // --------------------------------------------------------------- selection
  function ensureVisible(node) {
    if (!node) return;
    let changed = false;
    if (!state.visibleTypes.has(node.type)) { state.visibleTypes.add(node.type); changed = true; }
    if (node.type === 'source' && !isVisible(node)) { state.sourceFilter = 'all'; changed = true; }
    if (changed) { rebuildGraph(); buildFilters(); }
  }

  function selectNode(id, opts) {
    const n = state.nodeById.get(id);
    if (!n) return;
    opts = opts || {};
    ensureVisible(n);
    state.selected = id;
    if (opts.switchTab) activateTab('inspector');
    updateSelectionVisuals();
    syncLabels();
    renderInspector();
    updateHash();
    if (n.type === 'source') ensureFullSources();
    if (opts.focus) focusNode(n);
  }

  function clearSelection() {
    state.selected = null;
    updateSelectionVisuals();
    syncLabels();
    renderInspector();
    updateHash();
  }

  function focusNode(n) {
    if (!n) return;
    const target = new THREE.Vector3(n.x, n.y, n.z);
    const dir = camera.position.clone().sub(controls.target);
    if (dir.lengthSq() < 1e-6) dir.set(0, 0.2, 1);
    dir.normalize().multiplyScalar(150);
    camera.position.copy(target.clone().add(dir));
    controls.target.copy(target);
    controls.update();
  }

  function resetView() {
    camera.position.set(0, 22, 335);
    controls.target.set(0, 0, 0);
    controls.update();
  }

  // --------------------------------------------------------------- inspector
  function sourceFull(id) {
    return state.fullSources && state.fullSources[id] ? state.fullSources[id] : null;
  }

  function ensureFullSources() {
    if (state.fullSourcesPromise) return state.fullSourcesPromise;
    state.fullSourcesPromise = fetch('data/sources.json')
      .then((r) => r.json())
      .then((doc) => {
        state.fullSources = {};
        for (const s of doc.sources || []) state.fullSources[s.id] = s;
        if (state.selected && state.nodeById.get(state.selected).type === 'source') renderInspector();
      })
      .catch(() => { state.fullSourcesPromise = null; });
    return state.fullSourcesPromise;
  }

  function chipList(items, gold) {
    if (!items || !items.length) return '';
    return `<div class="tag-list">${items.map((x) => `<span class="tag${gold ? ' gold' : ''}">${esc(x)}</span>`).join('')}</div>`;
  }

  function linkRows(ids, type) {
    if (!ids || !ids.length) return '';
    return `<div class="link-list">${ids.map((id) => {
      const n = state.nodeById.get(id);
      if (!n) return '';
      const label = nodeLabel(n);
      return `<button class="link-row" data-select="${esc(id)}"><span class="lr-dot" style="background:${colorOf(n)}"></span><span class="lr-main">${esc(label)}</span><span class="lr-id">${esc(id)}</span></button>`;
    }).join('')}</div>`;
  }

  function section(title, body) {
    if (!body) return '';
    return `<div class="insp-section"><h3>${esc(title)}</h3>${body}</div>`;
  }

  function renderInspector() {
    const empty = $('#inspectorEmpty');
    const content = $('#inspectorContent');
    const n = state.selected ? state.nodeById.get(state.selected) : null;
    if (!n) {
      empty.hidden = false; content.hidden = true; content.innerHTML = '';
      return;
    }
    empty.hidden = true; content.hidden = false;
    const color = colorOf(n);
    let kicker = '', title = nodeLabel(n), sub = '', desc = '', body = '', actions = '';
    const isSource = n.type === 'source';
    const full = isSource ? sourceFull(n.id) : null;
    if (n.type === 'concept') {
      kicker = `<span class="badge" style="color:${color};border-color:${color}55">${esc(t('conceptBadge'))}</span><span class="badge">${esc(typeLabel(n.subtype))}</span>`;
      sub = `${n.id} · ${(n.tags || []).join(' · ')}`;
      desc = nodeDesc(n);
      let html = '';
      if (n.abaqus && n.abaqus.length) html += section(t('abaqusKeywords'), chipList(n.abaqus, true));
      if (n.best_for && n.best_for.length) html += section(t('bestFor'), `<p>${esc(n.best_for.join('; '))}</p>`);
      if (n.avoid) html += section(t('avoid'), `<p>${esc(n.avoid)}</p>`);
      if (n.checks && n.checks.length) html += section(t('checks'), `<p>${esc(n.checks.join('; '))}</p>`);
      if (n.related && n.related.length) html += section(t('relatedConcepts'), linkRows(n.related.slice(0, 12)));
      if (n.source_ids && n.source_ids.length) html += section(t('sources'), linkRows(n.source_ids.slice(0, 14)));
      body = html;
      actions = `<button class="action-btn primary" data-action="focus">${esc(t('focus'))}</button><button class="action-btn" data-action="copy">${esc(t('copyId'))}</button>`;
    } else if (n.type === 'rule') {
      kicker = `<span class="badge sev-${esc(n.severity)}">${esc(severityLabel(n.severity))}</span><span class="badge">${esc(t('ruleBadge'))}</span>`;
      sub = `${n.id} · ${n.subtype}`;
      desc = nodeDesc(n);
      let html = '';
      html += section(t('keyChecks'), `<p class="rule-box">${esc(n.desc_en || '')}</p>`);
      if (n.check) html += section(t('checks'), `<p><code>${esc(n.check)}</code></p>`);
      if (n.related && n.related.length) html += section(t('relatedConcepts'), linkRows(n.related.slice(0, 12)));
      if (n.source_ids && n.source_ids.length) html += section(t('sources'), linkRows(n.source_ids.slice(0, 14)));
      body = html;
      actions = `<button class="action-btn primary" data-action="focus">${esc(t('focus'))}</button><button class="action-btn" data-action="copy">${esc(t('copyId'))}</button>`;
    } else if (n.type === 'archetype') {
      const a = state.archetypes[n.id] || {};
      kicker = `<span class="badge" style="color:${color};border-color:${color}55">${esc(t('archetypeBadge'))}</span><span class="badge">${esc(a.span_range || n.span_range || '')}</span>`;
      sub = `${n.id} · ${a.bridge_family || ''}`;
      desc = state.lang === 'zh' ? (a.name_zh || nodeLabel(n)) : (a.name_en || nodeLabel(n));
      let html = '';
      const ideal = state.lang === 'zh' ? (a.idealization_zh || a.idealization) : a.idealization;
      const checks = state.lang === 'zh' ? (a.checks_zh || a.checks) : a.checks;
      const limits = state.lang === 'zh' ? (a.limitations_zh || a.limitations) : a.limitations;
      if (ideal && ideal.length) html += section(t('idealization'), `<p>${esc(ideal.join('; '))}</p>`);
      if (checks && checks.length) html += section(t('keyChecks'), `<p>${esc(checks.join('; '))}</p>`);
      if (limits && limits.length) html += section(t('limitations'), `<p>${esc(limits.join('; '))}</p>`);
      html += section(t('generator'), `<p>${a.generator ? `<code>${esc(a.generator)}</code>` : esc(t('noGenerator'))}</p>`);
      if (a.related_concepts && a.related_concepts.length) html += section(t('relatedConcepts'), linkRows(a.related_concepts.slice(0, 14)));
      if (a.source_ids && a.source_ids.length) html += section(t('sources'), linkRows(a.source_ids.slice(0, 14)));
      body = html;
      actions = `<button class="action-btn primary" data-action="focus">${esc(t('focus'))}</button><button class="action-btn" data-action="copy">${esc(t('copyId'))}</button>`;
    } else if (isSource) {
      const src = full || n;
      const lang = src.language || 'und';
      kicker = `<span class="badge" style="color:${color};border-color:${color}55">${esc(t('sourceBadge'))}</span><span class="badge">${esc(sourceTypeLabel(src.subtype || src.type))}</span>${src.is_oa ? `<span class="badge" style="color:#95e06c;border-color:#95e06c55">${esc(t('openAccess'))}</span>` : ''}`;
      title = src.title || n.label_en;
      sub = `${shortAuthors(src.authors || [])}${src.authors && src.authors.length ? ' · ' : ''}${src.year || ''}`;
      desc = src.abstract || '';
      let html = '';
      const rows = [];
      if (src.authors && src.authors.length) rows.push([t('authors'), src.authors.join(', ')]);
      if (src.year) rows.push([t('year'), src.year]);
      if (src.venue || src.publisher) rows.push([t('venue'), src.venue || src.publisher]);
      if (src.doi) rows.push([t('doi'), `<a href="https://doi.org/${esc(src.doi)}" target="_blank" rel="noopener">${esc(src.doi)}</a>`]);
      if (src.url) rows.push([t('url'), `<a href="${esc(src.url)}" target="_blank" rel="noopener">${esc(src.url.length > 64 ? src.url.slice(0, 64) + '…' : src.url)}</a>`]);
      rows.push([t('language'), lang]);
      rows.push([t('citedBy'), fmtNum(src.cited_by_count || 0)]);
      html += section(t('details'), `<dl class="kv">${rows.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${v}</dd>`).join('')}</dl>`);
      if (n.topics && n.topics.length) html += section(t('relatedConcepts'), linkRows(n.topics.slice(0, 14)));
      if (src.abstract) html += section(t('abstract'), `<p class="abstract">${esc(src.abstract)}</p>`);
      body = html;
      actions = `<button class="action-btn primary" data-action="focus">${esc(t('focus'))}</button>${src.url ? `<a class="action-btn" href="${esc(src.url)}" target="_blank" rel="noopener">${esc(t('openSource'))} ↗</a>` : ''}<button class="action-btn" data-action="copy">${esc(t('copyId'))}</button>`;
    }
    content.innerHTML = `
      <div class="insp-head">
        <div class="insp-orb" style="color:${color};border-color:${color}55">${esc((n.type || '?')[0].toUpperCase())}</div>
        <div class="insp-head-text">
          <div class="insp-kicker">${kicker}</div>
          <h2 class="insp-title">${esc(title)}</h2>
          <p class="insp-sub">${esc(sub)}</p>
        </div>
      </div>
      ${desc ? `<div class="insp-section"><p>${esc(desc)}</p></div>` : ''}
      ${body}
      <div class="insp-actions">${actions}</div>
    `;
    $$('[data-select]', content).forEach((el) => el.addEventListener('click', () => selectNode(el.dataset.select, { focus: true })));
    $$('[data-action]', content).forEach((el) => {
      el.addEventListener('click', () => {
        if (el.dataset.action === 'focus') focusNode(state.nodeById.get(state.selected));
        if (el.dataset.action === 'copy') {
          const text = state.selected;
          if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(() => { el.textContent = t('copied'); setTimeout(() => { el.textContent = t('copyId'); }, 1200); });
        }
      });
    });
  }

  // --------------------------------------------------------------- library
  function sourceNodes() { return state.nodes.filter((n) => n.type === 'source'); }

  function filteredSources() {
    const q = state.libraryQuery.trim().toLowerCase();
    return sourceNodes().filter((n) => {
      if (state.libraryLang !== 'all') {
        if (state.libraryLang === 'other') { if (['en', 'zh'].includes(n.language)) return false; }
        else if (n.language !== state.libraryLang) return false;
      }
      if (state.libraryType !== 'all' && sourceTypeGroup(n.subtype) !== state.libraryType) return false;
      if (!q) return true;
      const hay = [n.id, n.label_en, n.year, n.venue, (n.authors || []).join(' '), n.abstract, n.subtype].join(' ').toLowerCase();
      return q.split(/\s+/).every((tk) => hay.includes(tk));
    }).sort((a, b) => (b.year || 0) - (a.year || 0) || String(a.label_en).localeCompare(String(b.label_en)));
  }

  function renderLibrary() {
    const list = filteredSources();
    const pageSize = 25;
    const pages = Math.max(1, Math.ceil(list.length / pageSize));
    state.libraryPage = Math.min(Math.max(1, state.libraryPage), pages);
    const slice = list.slice((state.libraryPage - 1) * pageSize, state.libraryPage * pageSize);
    $('#libraryCount').textContent = `${fmtNum(list.length)} / ${fmtNum(sourceNodes().length)}`;
    $('#pageInfo').textContent = `${state.libraryPage} / ${pages}`;
    $('#pagePrev').disabled = state.libraryPage <= 1;
    $('#pageNext').disabled = state.libraryPage >= pages;
    const box = $('#libraryList');
    if (!slice.length) { box.innerHTML = `<div class="search-empty">${esc(t('noResults'))}</div>`; return; }
    box.innerHTML = slice.map((n) => `
      <div class="lib-item" data-id="${esc(n.id)}">
        <div class="li-top"><span class="li-type">${esc(sourceTypeLabel(n.subtype))}</span><span class="li-lang">${esc(n.year || '')} · ${esc(n.language || '')}</span></div>
        <div class="li-title">${esc(n.label_en)}</div>
        <div class="li-meta">${esc(shortAuthors(n.authors || []))}${n.venue ? ' · ' + esc(n.venue) : ''}</div>
      </div>
    `).join('');
    $$('.lib-item', box).forEach((el) => el.addEventListener('click', () => selectNode(el.dataset.id, { focus: true, switchTab: true })));
  }

  // --------------------------------------------------------------- about
  function renderAbout() {
    const s = state.graph.stats;
    const box = $('#aboutContent');
    if (!box) return;
    if (state.lang === 'zh') {
      box.innerHTML = `
        <h3>${esc(t('aboutTitle'))}</h3>
        <p>${esc(t('aboutBody'))}</p>
        <h3>${esc(t('aboutCorpus'))}</h3>
        <ul>
          <li><strong>${fmtNum(s.sources)}</strong> 项资料：${fmtNum(s.sources - s.manuals - s.repositories)} 篇学术记录、${fmtNum(s.manuals)} 条 Abaqus 2024 官方文档条目、${fmtNum(s.repositories)} 个公开 GitHub 仓库。</li>
          <li><strong>${fmtNum(s.chinese_sources)}</strong> 项中文资料；<strong>${fmtNum(s.open_access || 0)}</strong> 项开放获取；含 DOI 的记录 ${fmtNum(s.with_doi || 0)} 项。</li>
          <li>证据摘录：15 篇开放获取论文的 120 条建模相关句子，保存在 <code>data/evidence/</code>。</li>
        </ul>
        <h3>${esc(t('aboutGraph'))}</h3>
        <ul>
          <li>${fmtNum(s.nodes)} 个节点、${fmtNum(s.edges)} 条连线：${fmtNum(s.concepts)} 个概念、${fmtNum(s.rules)} 条规则、${fmtNum(s.archetypes)} 个桥型原型。</li>
          <li>概念覆盖 11 类：桥型、单元、截面、材料、约束、网格、分析、荷载、输出、流程、常见错误。</li>
          <li>3D 位置由确定性聚类与关联布局生成；连线包括“提及”“支持”“使用”“约束”“相关”。</li>
        </ul>
        <h3>${esc(t('aboutMethod'))}</h3>
        <p>${esc(t('aboutMethodText'))}</p>
        <p>官方文档条目指向 <code>help.3ds.com/2024/English/…</code>，需要机构账号访问；GitHub 仓库来自 GitHub REST API。所有来源编号可在 <code>data/sources.json</code> 中核对。</p>
        <h3>${esc(t('aboutLimits'))}</h3>
        <p>${esc(t('aboutLimitText'))}</p>
        <p><a href="../README.zh-CN.md" target="_blank">${esc(t('openGuide'))} ↗</a> · <a href="data/graph.json" target="_blank">${esc(t('openGraph'))} ↗</a> · <a href="data/sources.json" target="_blank">${esc(t('openSources'))} ↗</a></p>
      `;
    } else {
      box.innerHTML = `
        <h3>${esc(t('aboutTitle'))}</h3>
        <p>${esc(t('aboutBody'))}</p>
        <h3>${esc(t('aboutCorpus'))}</h3>
        <ul>
          <li><strong>${fmtNum(s.sources)}</strong> sources: ${fmtNum(s.sources - s.manuals - s.repositories)} scholarly records, ${fmtNum(s.manuals)} Abaqus 2024 official documentation entries, and ${fmtNum(s.repositories)} public GitHub repositories.</li>
          <li><strong>${fmtNum(s.chinese_sources)}</strong> Chinese-language sources; <strong>${fmtNum(s.open_access || 0)}</strong> open access; ${fmtNum(s.with_doi || 0)} records with a DOI.</li>
          <li>Evidence excerpts: 120 modelling sentences from 15 open-access papers in <code>data/evidence/</code>.</li>
        </ul>
        <h3>${esc(t('aboutGraph'))}</h3>
        <ul>
          <li>${fmtNum(s.nodes)} nodes and ${fmtNum(s.edges)} links: ${fmtNum(s.concepts)} concepts, ${fmtNum(s.rules)} rules, ${fmtNum(s.archetypes)} bridge archetypes.</li>
          <li>Concepts span 11 families: bridge type, element, section, material, constraint, mesh, analysis, load, output, workflow, pitfall.</li>
          <li>3D positions come from a deterministic cluster/association layout; links mean “mentions”, “supported by”, “uses”, “governs”, or “related”.</li>
        </ul>
        <h3>${esc(t('aboutMethod'))}</h3>
        <p>${esc(t('aboutMethodText'))}</p>
        <p>Official documentation entries point to <code>help.3ds.com/2024/English/…</code> and require institutional access; repository metadata comes from the GitHub REST API. Every source ID can be checked in <code>data/sources.json</code>.</p>
        <h3>${esc(t('aboutLimits'))}</h3>
        <p>${esc(t('aboutLimitText'))}</p>
        <p><a href="../README.md" target="_blank">${esc(t('openGuide'))} ↗</a> · <a href="data/graph.json" target="_blank">${esc(t('openGraph'))} ↗</a> · <a href="data/sources.json" target="_blank">${esc(t('openSources'))} ↗</a></p>
      `;
    }
  }

  // --------------------------------------------------------------- tabs/hash
  function activateTab(name) {
    state.tab = name;
    $$('.tab').forEach((b) => b.classList.toggle('active', b.dataset.tab === name));
    $$('.tab-panel').forEach((p) => p.classList.toggle('active', p.id === 'tab' + name[0].toUpperCase() + name.slice(1)));
  }

  function updateHash() {
    const parts = [];
    if (state.selected) parts.push('node=' + encodeURIComponent(state.selected));
    if (state.lang === 'zh') parts.push('lang=zh');
    const hash = parts.length ? '#' + parts.join('&') : '';
    try { history.replaceState(null, '', location.pathname + location.search + hash); } catch (e) { /* ignore */ }
  }

  function readUrlState() {
    const hashParams = new URLSearchParams(location.hash.replace(/^#/, ''));
    const queryParams = new URLSearchParams(location.search);
    const node = hashParams.get('node') || queryParams.get('node');
    const lang = hashParams.get('lang') || queryParams.get('lang');
    if (lang === 'en' || lang === 'zh') {
      state.lang = lang;
      return { node: node, explicitLang: true };
    }
    return { node: node, explicitLang: false };
  }

  // --------------------------------------------------------------- setup
  function bindUI() {
    $('#repoLink').href = REPO_URL;
    $('#langToggle').addEventListener('click', () => setLang(state.lang === 'en' ? 'zh' : 'en'));
    $('#toggleIntro').addEventListener('click', () => $('#introPanel').classList.toggle('open'));
    $('#toggleAll').addEventListener('click', () => {
      state.visibleTypes = new Set(['source', 'concept', 'rule', 'archetype']);
      state.sourceFilter = 'all';
      rebuildGraph();
      buildFilters();
    });
    $$('.tab').forEach((b) => b.addEventListener('click', () => activateTab(b.dataset.tab)));
    $('#btnReset').addEventListener('click', resetView);
    $('#btnRotate').addEventListener('click', () => {
      state.rotate = !state.rotate;
      controls.autoRotate = state.rotate;
      $('#btnRotate').classList.toggle('active', state.rotate);
    });
    $('#btnLabels').addEventListener('click', () => {
      state.showLabels = !state.showLabels;
      $('#labels').style.display = state.showLabels ? '' : 'none';
      $('#btnLabels').classList.toggle('active', state.showLabels);
    });
    $('#btnFocus').addEventListener('click', () => {
      const n = state.selected ? state.nodeById.get(state.selected) : null;
      if (n) { ensureVisible(n); focusNode(n); }
    });
    $('#search').addEventListener('input', renderSearchResults);
    $('#search').addEventListener('focus', () => { if ($('#search').value.trim()) renderSearchResults(); });
    $('#search').addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape') { $('#searchResults').hidden = true; $('#search').blur(); }
      if (ev.key === 'Enter' && state.searchResults.length) chooseSearch(state.searchResults[0].id);
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
        if (!state.searchResults.length) return;
        ev.preventDefault();
        const dir = ev.key === 'ArrowDown' ? 1 : -1;
        state.searchActive = (state.searchActive + dir + state.searchResults.length) % state.searchResults.length;
        $$('.search-item').forEach((el, i) => el.classList.toggle('active', i === state.searchActive));
      }
    });
    document.addEventListener('click', (ev) => {
      if (!ev.target.closest('.search-wrap')) $('#searchResults').hidden = true;
    });
    document.addEventListener('keydown', (ev) => {
      if (ev.key === '/' && document.activeElement !== $('#search') && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) {
        ev.preventDefault(); $('#search').focus();
      }
      if (ev.key === 'Escape') { $('#searchResults').hidden = true; $('#tooltip').classList.remove('show'); }
    });
    $('#librarySearch').addEventListener('input', (ev) => { state.libraryQuery = ev.target.value; state.libraryPage = 1; renderLibrary(); });
    $('#libraryLang').addEventListener('change', (ev) => { state.libraryLang = ev.target.value; state.libraryPage = 1; renderLibrary(); });
    $('#libraryType').addEventListener('change', (ev) => { state.libraryType = ev.target.value; state.libraryPage = 1; renderLibrary(); });
    $('#pagePrev').addEventListener('click', () => { state.libraryPage = Math.max(1, state.libraryPage - 1); renderLibrary(); });
    $('#pageNext').addEventListener('click', () => { state.libraryPage += 1; renderLibrary(); });
    $$('.quick-chip').forEach((el) => el.addEventListener('click', () => selectNode(el.dataset.select, { focus: true })));
  }

  async function boot() {
    try {
      const [graph, archDoc] = await Promise.all([
        fetch('data/graph.json').then((r) => { if (!r.ok) throw new Error('graph.json'); return r.json(); }),
        fetch('data/archetypes.json').then((r) => r.ok ? r.json() : { archetypes: [] }).catch(() => ({ archetypes: [] }))
      ]);
      state.graph = graph;
      state.nodes = graph.nodes;
      state.edges = graph.edges;
      state.nodeById = new Map(state.nodes.map((n) => [n.id, n]));
      for (const a of archDoc.archetypes || []) state.archetypes[a.id] = a;
      const urlState = readUrlState();
      const hashNode = urlState.node;
      if (!urlState.explicitLang) {
        try { const saved = localStorage.getItem('abaqus-atlas-lang'); if (saved === 'en' || saved === 'zh') state.lang = saved; } catch (e) { /* ignore */ }
      }
      initScene();
      buildSearchIndex();
      bindUI();
      buildFilters();
      buildLegend();
      applyI18n();
      updateStats();
      renderLibrary();
      renderAbout();
      await rebuildGraph();
      $('#loading').classList.add('hidden');
      if (hashNode && state.nodeById.has(hashNode)) {
        selectNode(hashNode, { focus: false, switchTab: true });
      } else {
        renderInspector();
      }
    } catch (err) {
      console.error(err);
      const loading = $('#loading');
      loading.innerHTML = `<div class="loading-text"><strong>${esc(t('loadingTitle'))}</strong><span style="max-width:420px;text-align:center;line-height:1.6;text-transform:none;letter-spacing:0">${esc(t('loadingError'))}</span></div>`;
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
