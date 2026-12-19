// Tales Doom — Procgen Lab Plugin for Asset Studio Hub (`uiModule: "studio-plugins/procgen.mjs"`).
// Self-contained ESM module backed by Rusty Tales Workbench's /api/procgen, /api/procgen/run, and /api/procgen/save.
// Also exports `collectionEditors.generators` so selecting a generator in Asset Studio's Data tab renders a live map preview.

function esc(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

const REGION_PALETTE = [
  '#384c3d', '#3a4a5e', '#4c4637', '#4e3c58', '#365852', '#5b4238', '#465438', '#563946',
  '#3b4661', '#5a503a', '#483d58', '#3c5347',
];

const FEATURE_STYLE = {
  entry:          { bg: '#2f9e66', fg: '#ffffff', tag: 'IN', shape: 'circle',  label: 'Fireteam Entry' },
  exit:           { bg: '#e5b84b', fg: '#14120d', tag: 'EX', shape: 'star',    label: 'Exit Airlock' },
  blue_keycard:   { bg: '#2e9bff', fg: '#ffffff', tag: 'BK', shape: 'star',    label: 'Blue Keycard' },
  security_relay: { bg: '#22d3ee', fg: '#061920', tag: 'RL', shape: 'star',    label: 'Override Relay' },
  uac_terminal:   { bg: '#38bdf8', fg: '#081822', tag: 'TM', shape: 'square',  label: 'UAC Terminal' },
  rad_suit:       { bg: '#c6f135', fg: '#111a05', tag: 'RS', shape: 'diamond', label: 'Rad-Suit' },
  secret_cache:   { bg: '#c084fc', fg: '#14081f', tag: 'SC', shape: 'star',    label: 'Secret Cache' },
  weapon_crate:   { bg: '#f59e0b', fg: '#170f03', tag: 'WC', shape: 'square',  label: 'Weapon Crate' },
  gadget_locker:  { bg: '#14b8a6', fg: '#041a18', tag: 'GL', shape: 'square',  label: 'Gear Case' },
  sergeant:       { bg: '#ff2d55', fg: '#ffffff', tag: 'SG', shape: 'diamond', label: 'Armored Sgt' },
  stalker:        { bg: '#ff5500', fg: '#ffffff', tag: 'ST', shape: 'diamond', label: 'Hellion Stalker' },
  imp:            { bg: '#e86a17', fg: '#ffffff', tag: 'I',  shape: 'diamond', label: 'Hellion Imp' },
  breacher:       { bg: '#a62639', fg: '#ffffff', tag: 'B',  shape: 'circle',  label: 'Former Breacher' },
  trooper:        { bg: '#c84b31', fg: '#ffffff', tag: 'T',  shape: 'circle',  label: 'Acid Skitter' },
  zbot_rifleman:  { bg: '#65a30d', fg: '#0c1a04', tag: 'ZR', shape: 'diamond', label: 'Infested Rifleman' },
  zbot_breacher:  { bg: '#84cc16', fg: '#0c1a04', tag: 'ZB', shape: 'diamond', label: 'Infested Breacher' },
  barricade:      { bg: '#78716c', fg: '#ffffff', tag: 'cv', shape: 'square',  label: 'Barricade' },
  column:         { bg: '#64748b', fg: '#ffffff', tag: 'cl', shape: 'square',  label: 'Column' },
  crate:          { bg: '#a16207', fg: '#ffffff', tag: 'cr', shape: 'square',  label: 'Supply Crate' },
  bulkhead:       { bg: '#57534e', fg: '#ffffff', tag: 'bk', shape: 'square',  label: 'Weak Bulkhead' },
  barrel:         { bg: '#a4d63c', fg: '#111907', tag: '!',  shape: 'diamond', label: 'Acid Pod' },
  armor_blue:     { bg: '#3b82f6', fg: '#ffffff', tag: 'MA', shape: 'diamond', label: 'MegaArmor' },
  armor_green:    { bg: '#3cb371', fg: '#07170e', tag: 'A',  shape: 'diamond', label: 'Green Armor' },
  medikit:        { bg: '#26b078', fg: '#ffffff', tag: '✚',  shape: 'square',  label: 'Medikit' },
  stimpack:       { bg: '#4cc9a0', fg: '#091813', tag: '+',  shape: 'square',  label: 'Stimpack' },
  shell_box:      { bg: '#f97316', fg: '#ffffff', tag: 'SB', shape: 'square',  label: 'Shell Box' },
  shell_pack:     { bg: '#d96b38', fg: '#ffffff', tag: 's',  shape: 'square',  label: 'Shells' },
  ammo_clip:      { bg: '#d9a441', fg: '#171206', tag: 'a',  shape: 'square',  label: '9mm Clip' },
  light:             { bg: '#7fb3c8', fg: '#0c1519', tag: '☀',  shape: 'square',  label: 'Overhead Lamp' },
  light_sconce:      { bg: '#f6c478', fg: '#1a1104', tag: '☀',  shape: 'square',  label: 'Wall Sconce' },
  light_blue:        { bg: '#58b4ff', fg: '#071422', tag: '☀',  shape: 'square',  label: 'Blue Beacon' },
  light_amber:       { bg: '#ffb84d', fg: '#1e1204', tag: '☀',  shape: 'square',  label: 'Foundry Lamp' },
  light_green:       { bg: '#52e67c', fg: '#061a0c', tag: '☀',  shape: 'square',  label: 'Nukage Glow' },
  light_red:         { bg: '#ff4d4d', fg: '#ffffff', tag: '☀',  shape: 'square',  label: 'Alarm Strobe' },
  light_flicker_dim: { bg: '#94a3b8', fg: '#0f172a', tag: '⚡', shape: 'square',  label: 'Duct Flicker' },
};

const HOSTILE_KINDS = new Set(['trooper', 'breacher', 'imp', 'sergeant', 'stalker', 'zbot_rifleman', 'zbot_breacher']);

const DEFAULT_SEEDS = {
  phobos_sector_1: { seed: 42, instance: 'sector_1' },
  phobos_sector_2: { seed: 42, instance: 'sector_2' },
  phobos_sector_3: { seed: 42, instance: 'sector_3' },
};

function featureStyle(kind) {
  if (FEATURE_STYLE[kind]) return FEATURE_STYLE[kind];
  return {
    bg: '#8894a8',
    fg: '#101318',
    tag: String(kind || '?').slice(0, 2).toUpperCase(),
    shape: 'circle',
    label: kind,
  };
}

function heatColor(t) {
  const c = Math.max(0, Math.min(1, Number.isFinite(t) ? t : 0));
  const stops = [
    [16, 30, 56],
    [42, 146, 148],
    [224, 166, 66],
    [214, 72, 58],
  ];
  const scaled = c * (stops.length - 1);
  const idx = Math.min(stops.length - 2, Math.floor(scaled));
  const f = scaled - idx;
  const a = stops[idx];
  const b = stops[idx + 1];
  const r = Math.round(a[0] + (b[0] - a[0]) * f);
  const g = Math.round(a[1] + (b[1] - a[1]) * f);
  const bl = Math.round(a[2] + (b[2] - a[2]) * f);
  return `rgb(${r},${g},${bl})`;
}

function summarizeCanvas(canvas) {
  if (!canvas) return { passable: 0, total: 0, pct: 0, regions: 0, doors: 0, hostiles: 0, featureCounts: {} };
  const rows = canvas.rows || [];
  let passable = 0;
  const total = canvas.width * canvas.height;
  const regionSet = new Set();
  for (let y = 0; y < canvas.height; y++) {
    const row = rows[y] || '';
    const rrow = canvas.regions?.[y] || [];
    for (let x = 0; x < canvas.width; x++) {
      if (row[x] && row[x] !== '#') passable++;
      if ((rrow[x] || 0) > 0) regionSet.add(rrow[x]);
    }
  }
  const featureCounts = {};
  let hostiles = 0;
  for (const f of canvas.features || []) {
    if (f.kind === 'room') continue;
    featureCounts[f.kind] = (featureCounts[f.kind] || 0) + 1;
    if (HOSTILE_KINDS.has(f.kind)) hostiles++;
  }
  const doors = (canvas.edges || []).filter((e) => e.mark && e.mark.includes('door')).length;
  return {
    passable,
    total,
    pct: total ? Math.round((passable / total) * 100) : 0,
    regions: regionSet.size,
    doors,
    hostiles,
    featureCounts,
  };
}

function computeTacticalChannels(layerCanvas, solidGlyphs) {
  const w = layerCanvas.width;
  const h = layerCanvas.height;
  const rows = layerCanvas.rows || [];
  const pass = (x, y) => x >= 0 && y >= 0 && x < w && y < h && rows[y]?.[x] && !solidGlyphs.has(rows[y][x]);

  // 1) Cardinal firing sightline length (max open cells along N/S or E/W, normalized to 8 cells)
  const sight = Array.from({ length: h }, () => Array(w).fill(0));
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (!pass(x, y)) continue;
      let horiz = 0;
      for (let d = 1; pass(x + d, y); d++) horiz++;
      for (let d = 1; pass(x - d, y); d++) horiz++;
      let vert = 0;
      for (let d = 1; pass(x, y + d); d++) vert++;
      for (let d = 1; pass(x, y - d); d++) vert++;
      sight[y][x] = Math.min(1, Math.max(horiz, vert) / 8);
    }
  }

  // 2) BFS step distance from entry + cardinal LOS from entry
  const dist = Array.from({ length: h }, () => Array(w).fill(0));
  const entryLos = Array.from({ length: h }, () => Array(w).fill(0));
  const entry = (layerCanvas.features || []).find((f) => f.kind === 'entry');
  if (entry && pass(entry.x, entry.y)) {
    const raw = Array.from({ length: h }, () => Array(w).fill(-1));
    const q = [[entry.x, entry.y]];
    raw[entry.y][entry.x] = 0;
    let maxD = 1;
    while (q.length) {
      const [cx, cy] = q.shift();
      const nd = raw[cy][cx] + 1;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = cx + dx;
        const ny = cy + dy;
        if (pass(nx, ny) && raw[ny][nx] < 0) {
          raw[ny][nx] = nd;
          if (nd > maxD) maxD = nd;
          q.push([nx, ny]);
        }
      }
    }
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        if (raw[y][x] >= 0) dist[y][x] = raw[y][x] / maxD;
      }
    }
    entryLos[entry.y][entry.x] = 1;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      for (let d = 1; pass(entry.x + dx * d, entry.y + dy * d); d++) {
        entryLos[entry.y + dy * d][entry.x + dx * d] = 1;
      }
    }
  }

  return { sightline: sight, dist_entry: dist, entry_los: entryLos };
}

function drawDungeonCanvas(canvasEl, layerCanvas, opts = {}) {
  const {
    viewMode = 'terrain',
    showFeatures = true,
    showEdges = true,
    showGrid = true,
    showCoords = false,
    hoverCell = null,
    terrains = [],
    compact = false,
  } = opts;

  const ctx2d = canvasEl.getContext('2d');
  if (!layerCanvas || !ctx2d) return null;

  const w = layerCanvas.width;
  const h = layerCanvas.height;
  const pad = compact ? 8 : (showCoords ? 26 : 14);
  const dpr = Math.min(window.devicePixelRatio || 1, 2);

  const boxW = Math.max(compact ? 160 : 320, canvasEl.clientWidth || (compact ? 220 : 680));
  const boxH = Math.max(compact ? 110 : 240, canvasEl.clientHeight || (compact ? 155 : 460));
  const cell = Math.max(
    compact ? 6 : 14,
    Math.floor(Math.min((boxW - pad * 2) / w, (boxH - pad * 2) / h)),
  );
  const drawW = cell * w + pad * 2;
  const drawH = cell * h + pad * 2;

  canvasEl.width = Math.round(drawW * dpr);
  canvasEl.height = Math.round(drawH * dpr);
  canvasEl.style.width = `${drawW}px`;
  canvasEl.style.height = `${drawH}px`;

  ctx2d.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx2d.fillStyle = '#0c1014';
  ctx2d.fillRect(0, 0, drawW, drawH);

  const solidGlyphs = new Set(terrains.filter((t) => t.solid).map((t) => t.glyph));
  if (solidGlyphs.size === 0) solidGlyphs.add('#');

  const rows = layerCanvas.rows || [];
  const regions = layerCanvas.regions || [];
  let channelGrid = null;
  if (viewMode.startsWith('ch:')) {
    channelGrid = layerCanvas.channels?.[viewMode.slice(3)] || null;
  } else if (viewMode.startsWith('tac:')) {
    const tac = computeTacticalChannels(layerCanvas, solidGlyphs);
    channelGrid = tac[viewMode.slice(4)] || null;
  }

  const isPassable = (x, y) => {
    if (x < 0 || y < 0 || x >= w || y >= h) return false;
    const ch = rows[y]?.[x];
    return Boolean(ch && !solidGlyphs.has(ch));
  };

  for (let y = 0; y < h; y++) {
    const row = rows[y] || '';
    const rrow = regions[y] || [];
    for (let x = 0; x < w; x++) {
      const px = pad + x * cell;
      const py = pad + y * cell;
      const glyph = row[x] || '#';
      const solid = solidGlyphs.has(glyph);
      const reg = rrow[x] || 0;

      const isDiag = glyph === 'a' || glyph === 'b' || glyph === 'c' || glyph === 'd';
      if (glyph === 'O') {
        // Riveted support pillar inside an arena
        ctx2d.fillStyle = '#383d38';
        ctx2d.fillRect(px, py, cell, cell);
        ctx2d.fillStyle = '#6e756a';
        const m = Math.max(1, Math.floor(cell * 0.14));
        ctx2d.fillRect(px + m, py + m, cell - m * 2, cell - m * 2);
      } else if (isDiag) {
        // 45-degree chamfered Doom corner
        ctx2d.fillStyle = '#12181c';
        ctx2d.fillRect(px, py, cell, cell);
        ctx2d.fillStyle = '#463f34';
        ctx2d.beginPath();
        if (glyph === 'a') { ctx2d.moveTo(px, py); ctx2d.lineTo(px + cell, py); ctx2d.lineTo(px, py + cell); }
        else if (glyph === 'b') { ctx2d.moveTo(px, py); ctx2d.lineTo(px + cell, py); ctx2d.lineTo(px + cell, py + cell); }
        else if (glyph === 'c') { ctx2d.moveTo(px, py); ctx2d.lineTo(px + cell, py + cell); ctx2d.lineTo(px, py + cell); }
        else { ctx2d.moveTo(px + cell, py); ctx2d.lineTo(px + cell, py + cell); ctx2d.lineTo(px, py + cell); }
        ctx2d.closePath();
        ctx2d.fill();
      } else if (solid) {
        ctx2d.fillStyle = '#12181c';
        ctx2d.fillRect(px, py, cell, cell);
      } else if (channelGrid) {
        ctx2d.fillStyle = heatColor(channelGrid[y]?.[x] ?? 0);
        ctx2d.fillRect(px, py, cell, cell);
      } else if (viewMode === 'regions') {
        ctx2d.fillStyle = reg > 0 ? REGION_PALETTE[(reg - 1) % REGION_PALETTE.length] : '#2e3832';
        ctx2d.fillRect(px, py, cell, cell);
      } else {
        // Doom terrain surface palette
        if (glyph === '~') {
          ctx2d.fillStyle = '#1f5a28';
          ctx2d.fillRect(px, py, cell, cell);
          if (cell >= 10) {
            ctx2d.fillStyle = 'rgba(110, 255, 120, 0.28)';
            ctx2d.fillRect(px + 2, py + Math.floor(cell * 0.45), Math.max(2, cell - 4), 2);
          }
        } else if (glyph === '=') {
          ctx2d.fillStyle = '#4e5f68';
          ctx2d.fillRect(px, py, cell, cell);
          if (cell >= 10) {
            ctx2d.strokeStyle = 'rgba(215, 232, 240, 0.35)';
            ctx2d.lineWidth = 1;
            ctx2d.strokeRect(px + 1.5, py + 1.5, cell - 3, cell - 3);
          }
        } else if (glyph === '^') {
          ctx2d.fillStyle = '#264466';
          ctx2d.fillRect(px, py, cell, cell);
        } else if (glyph === '+') {
          ctx2d.fillStyle = '#4f4638';
          ctx2d.fillRect(px, py, cell, cell);
        } else if (glyph === 'f') {
          ctx2d.fillStyle = '#47362b';
          ctx2d.fillRect(px, py, cell, cell);
        } else if (glyph === 'm') {
          ctx2d.fillStyle = '#243a52';
          ctx2d.fillRect(px, py, cell, cell);
        } else if (glyph === 'h') {
          ctx2d.fillStyle = '#36414a';
          ctx2d.fillRect(px, py, cell, cell);
        } else if (glyph === ',') {
          ctx2d.fillStyle = '#23282b';
          ctx2d.fillRect(px, py, cell, cell);
        } else if (glyph === 'S') {
          // Safe Drop-Pod Staging Airlock (100% enemy-free spawn zone)
          ctx2d.fillStyle = '#1e3a4c';
          ctx2d.fillRect(px, py, cell, cell);
          if (cell >= 10) {
            ctx2d.strokeStyle = 'rgba(56, 189, 248, 0.32)';
            ctx2d.lineWidth = 1;
            ctx2d.strokeRect(px + 1, py + 1, cell - 2, cell - 2);
          }
        } else {
          ctx2d.fillStyle = reg > 0 ? '#27312c' : '#1e2524';
          ctx2d.fillRect(px, py, cell, cell);
        }
      }

      if (showGrid && !compact) {
        ctx2d.strokeStyle = solid ? 'rgba(255,255,255,0.03)' : 'rgba(180,210,190,0.10)';
        ctx2d.lineWidth = 1;
        ctx2d.strokeRect(px + 0.5, py + 0.5, cell - 1, cell - 1);
      }

      if (channelGrid && !solid && !compact && cell >= 28) {
        const val = channelGrid[y]?.[x];
        if (typeof val === 'number') {
          ctx2d.fillStyle = val > 0.55 ? '#101318' : '#e6ece8';
          ctx2d.font = `600 ${Math.max(9, Math.floor(cell * 0.28))}px ui-monospace, monospace`;
          ctx2d.textAlign = 'center';
          ctx2d.textBaseline = 'middle';
          ctx2d.fillText(val.toFixed(2).replace(/^0/, ''), px + cell / 2, py + cell / 2);
        }
      }
    }
  }

  // Structural UAC green-steel walls around passable cells & region boundaries
  ctx2d.strokeStyle = '#5c7862';
  ctx2d.lineWidth = compact ? 1.5 : 2.5;
  ctx2d.beginPath();
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (!isPassable(x, y)) continue;
      const px = pad + x * cell;
      const py = pad + y * cell;
      const reg = regions[y]?.[x] || 0;
      if (!isPassable(x, y - 1) || (reg > 0 && (regions[y - 1]?.[x] || 0) > 0 && regions[y - 1][x] !== reg)) {
        ctx2d.moveTo(px, py); ctx2d.lineTo(px + cell, py);
      }
      if (!isPassable(x, y + 1)) {
        ctx2d.moveTo(px, py + cell); ctx2d.lineTo(px + cell, py + cell);
      }
      if (!isPassable(x - 1, y) || (reg > 0 && (regions[y]?.[x - 1] || 0) > 0 && regions[y][x - 1] !== reg)) {
        ctx2d.moveTo(px, py); ctx2d.lineTo(px, py + cell);
      }
      if (!isPassable(x + 1, y)) {
        ctx2d.moveTo(px + cell, py); ctx2d.lineTo(px + cell, py + cell);
      }
    }
  }
  ctx2d.stroke();

  // Marked edges (blast doors, openings, secrets)
  if (showEdges && Array.isArray(layerCanvas.edges)) {
    for (const edge of layerCanvas.edges) {
      const [ax, ay] = edge.a;
      const [bx, by] = edge.b;
      const horiz = ax === bx;
      const mark = String(edge.mark || '').toLowerCase();
      let x1, y1, x2, y2;
      if (horiz) {
        const ey = Math.max(ay, by);
        x1 = pad + ax * cell + 2;
        x2 = pad + (ax + 1) * cell - 2;
        y1 = y2 = pad + ey * cell;
      } else {
        const ex = Math.max(ax, bx);
        x1 = x2 = pad + ex * cell;
        y1 = pad + ay * cell + 2;
        y2 = pad + (ay + 1) * cell - 2;
      }

      ctx2d.save();
      if (mark === 'open' || mark === 'opening') {
        ctx2d.strokeStyle = '#27312c';
        ctx2d.lineWidth = compact ? 2 : 3.5;
      } else if (mark.includes('secret')) {
        ctx2d.strokeStyle = '#c084fc';
        ctx2d.setLineDash([4, 3]);
        ctx2d.lineWidth = compact ? 2.5 : 4;
      } else if (mark.includes('oneway') || mark.includes('one_way')) {
        ctx2d.strokeStyle = '#2dd4bf';
        ctx2d.lineWidth = compact ? 2.5 : 4;
      } else if (edge.locked || edge.key || mark.includes('lock')) {
        ctx2d.strokeStyle = '#38bdf8';
        ctx2d.lineWidth = compact ? 3.5 : 5.5;
      } else {
        ctx2d.strokeStyle = '#e8b34a';
        ctx2d.lineWidth = compact ? 3 : 4.5;
      }
      ctx2d.beginPath();
      ctx2d.moveTo(x1, y1);
      ctx2d.lineTo(x2, y2);
      ctx2d.stroke();
      ctx2d.restore();
    }
  }

  // Features (skip generic 'room' markers; prioritize entry/exit/hostiles over lights when stacked)
  if (showFeatures && Array.isArray(layerCanvas.features)) {
    const priority = {
      entry: 0, exit: 1, blue_keycard: 2, security_relay: 2, uac_terminal: 3, secret_cache: 3,
      sergeant: 4, stalker: 4, imp: 5, breacher: 6, trooper: 7, barrel: 8,
      rad_suit: 9, armor_blue: 9, armor_green: 10, medikit: 11, stimpack: 12,
      shell_box: 13, shell_pack: 14, ammo_clip: 15,
      light_red: 18, light_blue: 19, light_amber: 19, light_green: 19, light: 20,
    };
    const grouped = new Map();
    for (const f of layerCanvas.features) {
      if (f.kind === 'room') continue;
      const key = `${f.x},${f.y}`;
      if (!grouped.has(key)) grouped.set(key, []);
      grouped.get(key).push(f);
    }

    for (const list of grouped.values()) {
      list.sort((a, b) => (priority[a.kind] ?? 15) - (priority[b.kind] ?? 15));
      const f = list[0];
      const st = featureStyle(f.kind);
      const cx = pad + f.x * cell + cell / 2;
      const cy = pad + f.y * cell + cell / 2;
      const r = Math.max(compact ? 3.2 : 5.5, cell * (compact ? 0.34 : 0.33));

      ctx2d.save();
      ctx2d.fillStyle = st.bg;
      ctx2d.strokeStyle = '#0c0e13';
      ctx2d.lineWidth = compact ? 1 : 1.6;

      ctx2d.beginPath();
      if (st.shape === 'diamond') {
        ctx2d.moveTo(cx, cy - r);
        ctx2d.lineTo(cx + r, cy);
        ctx2d.lineTo(cx, cy + r);
        ctx2d.lineTo(cx - r, cy);
        ctx2d.closePath();
      } else if (st.shape === 'square') {
        ctx2d.rect(cx - r * 0.85, cy - r * 0.85, r * 1.7, r * 1.7);
      } else if (st.shape === 'star') {
        for (let i = 0; i < 10; i++) {
          const rad = i % 2 === 0 ? r * 1.15 : r * 0.52;
          const ang = (Math.PI / 5) * i - Math.PI / 2;
          const sx = cx + Math.cos(ang) * rad;
          const sy = cy + Math.sin(ang) * rad;
          if (i === 0) ctx2d.moveTo(sx, sy);
          else ctx2d.lineTo(sx, sy);
        }
        ctx2d.closePath();
      } else {
        ctx2d.arc(cx, cy, r, 0, Math.PI * 2);
      }
      ctx2d.fill();
      ctx2d.stroke();

      if (!compact && cell >= 19) {
        ctx2d.fillStyle = st.fg;
        ctx2d.font = `700 ${Math.max(8, Math.floor(cell * 0.31))}px system-ui, sans-serif`;
        ctx2d.textAlign = 'center';
        ctx2d.textBaseline = 'middle';
        ctx2d.fillText(st.tag, cx, cy + 0.5);
      }
      ctx2d.restore();
    }
  }

  if (showCoords && !compact) {
    ctx2d.fillStyle = 'rgba(185, 210, 195, 0.55)';
    ctx2d.font = '10px ui-monospace, monospace';
    ctx2d.textAlign = 'center';
    ctx2d.textBaseline = 'middle';
    for (let x = 0; x < w; x++) {
      ctx2d.fillText(String(x), pad + x * cell + cell / 2, pad / 2);
    }
    for (let y = 0; y < h; y++) {
      ctx2d.fillText(String(y), pad / 2, pad + y * cell + cell / 2);
    }
  }

  if (hoverCell && hoverCell.x >= 0 && hoverCell.y >= 0 && hoverCell.x < w && hoverCell.y < h) {
    ctx2d.strokeStyle = '#ffd166';
    ctx2d.lineWidth = 2;
    ctx2d.strokeRect(pad + hoverCell.x * cell + 1, pad + hoverCell.y * cell + 1, cell - 2, cell - 2);
  }

  return { pad, cell, w, h };
}

function parseRoute(route) {
  const clean = String(route || '').replace(/^\/+/, '').trim();
  if (!clean) return {};
  const [pathPart, qs] = clean.split('?');
  const out = { generatorId: pathPart || '' };
  if (qs) {
    const sp = new URLSearchParams(qs);
    if (sp.get('seed')) out.seed = Number(sp.get('seed'));
    if (sp.get('instance')) out.instance = sp.get('instance');
    if (sp.get('mode')) out.mode = sp.get('mode');
    if (sp.get('depth')) out.depth = Number(sp.get('depth'));
  }
  return out;
}

export function mount(container, ctx) {
  let disposed = false;
  let generators = [];
  let selectedGen = null;
  let mode = 'inspect'; // 'inspect' | 'compare' | 'batch'
  let seed = 42;
  let seedB = 43;
  let instance = 'sector_1';
  let params = {};
  let edits = new Map();
  let layerIdx = -1;
  let viewMode = 'terrain';
  let showFeatures = true;
  let showEdges = true;
  let showGrid = true;
  let showCoords = true;
  let runA = null;
  let runB = null;
  let batchResults = [];
  let batchRunning = false;
  let batchCount = 12;
  let hoverCell = null;
  let lastLayoutA = null;
  let debounceTimer = null;
  let runToken = 0;

  const api = async (path, init) => {
    const res = await fetch(`${ctx.extBase}${path}`, {
      headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
      ...init,
    });
    const text = await res.text();
    let body = {};
    try {
      body = text ? JSON.parse(text) : {};
    } catch {
      body = { raw: text };
    }
    if (!res.ok) {
      throw new Error(body.error || `HTTP ${res.status}: ${text.slice(0, 180)}`);
    }
    return body;
  };

  container.innerHTML = `
    <div style="display:flex;flex-direction:column;width:100%;height:100%;min-height:0;overflow:hidden;background:var(--bg,#0e1117);color:var(--text,#e6dfd0)">
      <div class="as-toolbar" style="flex-wrap:wrap;gap:6px 10px;padding:8px 12px;flex-shrink:0;border-bottom:1px solid var(--border,#2a303c)">
        <div class="as-toolbar-group" style="gap:8px">
          <strong style="font-size:13.5px">🗺️ Phobos Procgen Lab</strong>
          <span class="as-pill as-pill-muted" data-role="status-pill">Connecting…</span>
          <div style="display:inline-flex;border:1px solid var(--border,#2e3442);border-radius:6px;overflow:hidden">
            <button type="button" class="as-btn as-btn-sm" data-mode="inspect" style="border:0;border-radius:0">Inspect</button>
            <button type="button" class="as-btn as-btn-sm" data-mode="compare" style="border:0;border-radius:0">Compare A/B</button>
            <button type="button" class="as-btn as-btn-sm" data-mode="batch" style="border:0;border-radius:0">Batch Gallery</button>
          </div>
          <div style="display:inline-flex;border:1px solid var(--border,#2e3442);border-radius:6px;overflow:hidden" title="Sector depth presets">
            <button type="button" class="as-btn as-btn-sm" data-sector="1" style="border:0;border-radius:0">Sector 1</button>
            <button type="button" class="as-btn as-btn-sm" data-sector="2" style="border:0;border-radius:0">Sector 2</button>
            <button type="button" class="as-btn as-btn-sm" data-sector="3" style="border:0;border-radius:0">Sector 3</button>
          </div>
        </div>

        <div class="as-toolbar-group" style="gap:6px;flex-wrap:wrap;margin-left:auto">
          <label class="as-muted" style="font-size:11.5px;display:inline-flex;align-items:center;gap:4px">
            Seed
            <button type="button" class="as-btn as-btn-sm" data-act="seed-prev" title="Previous seed">−</button>
            <input type="number" class="as-select" data-role="seed-input" value="42" style="width:74px" />
            <button type="button" class="as-btn as-btn-sm" data-act="seed-next" title="Next seed">+</button>
            <button type="button" class="as-btn as-btn-sm" data-act="seed-rand" title="Random seed">🎲</button>
          </label>
          <label class="as-muted" data-role="seedb-wrap" style="display:none;font-size:11.5px;align-items:center;gap:4px">
            Seed B
            <input type="number" class="as-select" data-role="seedb-input" value="43" style="width:74px" />
          </label>
          <label class="as-muted" style="font-size:11.5px;display:inline-flex;align-items:center;gap:4px">
            Instance
            <input type="text" class="as-select" data-role="instance-input" value="sector_1" style="width:86px" />
          </label>
          <select class="as-select" data-role="view-select" title="Overlay view" style="min-width:136px">
            <option value="terrain">View: Terrain</option>
            <option value="regions">View: Regions</option>
          </select>
          <button type="button" class="as-btn as-btn-sm" data-act="open-data" title="Edit raw generator JSON in Data tab">📋 Data</button>
          <button type="button" class="as-btn as-btn-sm" data-act="open-playtest" title="Open Playtest tab">🎮 Playtest</button>
          <button type="button" class="as-btn as-btn-sm" data-act="reload" title="Reload generators from disk">↻</button>
        </div>
      </div>

      <div style="display:grid;grid-template-columns:250px minmax(0,1fr) 310px;flex:1;min-height:0;overflow:hidden">
        <!-- Left Rail: Generators + Layer Stepper -->
        <aside style="border-right:1px solid var(--border,#2a303c);display:flex;flex-direction:column;min-height:0;overflow:hidden">
          <div style="padding:10px;border-bottom:1px solid var(--border,#2a303c)">
            <div class="as-muted" style="font-size:11px;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px">Sector Generators</div>
            <div data-role="gen-list" style="display:flex;flex-direction:column;gap:5px"></div>
          </div>

          <div style="padding:10px;flex:1;min-height:0;display:flex;flex-direction:column;overflow:hidden">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px">
              <span class="as-muted" style="font-size:11px;text-transform:uppercase;letter-spacing:0.06em">Layer Stepper</span>
              <div style="display:inline-flex;gap:4px">
                <button type="button" class="as-btn as-btn-sm" data-act="layer-prev" title="Previous layer">◀</button>
                <button type="button" class="as-btn as-btn-sm" data-act="layer-next" title="Next layer">▶</button>
              </div>
            </div>
            <div data-role="layer-list" style="flex:1;overflow:auto;display:flex;flex-direction:column;gap:4px"></div>
          </div>

          <div data-role="diag-box" style="padding:10px;border-top:1px solid var(--border,#2a303c);font-size:11.5px;max-height:185px;overflow:auto"></div>
        </aside>

        <!-- Center Stage: Map Canvas / Compare / Batch Gallery -->
        <main style="display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden">
          <div style="padding:8px 12px;border-bottom:1px solid var(--border,#2a303c);display:flex;align-items:center;gap:12px;flex-wrap:wrap;font-size:12px">
            <strong data-role="stage-title">—</strong>
            <span class="as-muted" data-role="stage-meta"></span>
            <div style="margin-left:auto;display:inline-flex;gap:10px;align-items:center;font-size:11.5px">
              <label style="display:inline-flex;align-items:center;gap:4px;cursor:pointer"><input type="checkbox" data-toggle="features" checked /> Features</label>
              <label style="display:inline-flex;align-items:center;gap:4px;cursor:pointer"><input type="checkbox" data-toggle="edges" checked /> Doors/Edges</label>
              <label style="display:inline-flex;align-items:center;gap:4px;cursor:pointer"><input type="checkbox" data-toggle="grid" checked /> Grid</label>
              <label style="display:inline-flex;align-items:center;gap:4px;cursor:pointer"><input type="checkbox" data-toggle="coords" checked /> Coords</label>
            </div>
          </div>

          <div data-role="stage-body" style="flex:1;min-height:0;overflow:auto;padding:12px;display:flex;flex-direction:column;gap:10px">
            <div data-role="canvas-wrap" style="display:flex;gap:14px;flex-wrap:wrap;align-items:flex-start;justify-content:center;flex:1;min-height:280px">
              <div data-role="pane-a" style="display:flex;flex-direction:column;align-items:center;gap:6px;flex:1;min-width:300px">
                <div data-role="pane-a-head" class="as-muted" style="font-size:11.5px;display:none"></div>
                <canvas data-role="canvas-a" style="border:1px solid var(--border,#2e3442);border-radius:8px;cursor:crosshair;max-width:100%"></canvas>
              </div>
              <div data-role="pane-b" style="display:none;flex-direction:column;align-items:center;gap:6px;flex:1;min-width:300px">
                <div data-role="pane-b-head" class="as-muted" style="font-size:11.5px"></div>
                <canvas data-role="canvas-b" style="border:1px solid var(--border,#2e3442);border-radius:8px;max-width:100%"></canvas>
              </div>
            </div>

            <div data-role="batch-wrap" style="display:none;flex-direction:column;gap:10px">
              <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                <label class="as-muted" style="font-size:12px;display:inline-flex;align-items:center;gap:5px">
                  Seeds to sample
                  <select class="as-select" data-role="batch-count">
                    <option value="8">8 seeds</option>
                    <option value="12" selected>12 seeds</option>
                    <option value="16">16 seeds</option>
                  </select>
                </label>
                <button type="button" class="as-btn as-btn-sm as-btn-primary" data-act="run-batch">▶ Run Batch Sample</button>
                <span class="as-muted" data-role="batch-summary" style="font-size:12px"></span>
              </div>
              <div data-role="batch-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px"></div>
            </div>

            <div data-role="legend" style="display:flex;flex-wrap:wrap;gap:6px 12px;font-size:11px;padding:6px 10px;border:1px solid var(--border,#252b36);border-radius:6px;background:rgba(255,255,255,0.02)"></div>
          </div>

          <div style="padding:7px 12px;border-top:1px solid var(--border,#2a303c);display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:11.5px;background:rgba(0,0,0,0.2)">
            <div data-role="hover-info" class="as-mono as-muted" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Hover a cell to inspect terrain, region, features, and elevation/tactical channels.</div>
            <div style="display:inline-flex;align-items:center;gap:6px;flex-shrink:0">
              <code data-role="cli-cmd" class="as-muted" style="font-size:10.5px;max-width:340px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"></code>
              <button type="button" class="as-btn as-btn-sm" data-act="copy-cmd" title="Copy matching tales gen CLI command">Copy CLI</button>
            </div>
          </div>
        </main>

        <!-- Right Rail: Live Tuning & Save -->
        <aside style="border-left:1px solid var(--border,#2a303c);display:flex;flex-direction:column;min-height:0;overflow:hidden">
          <div style="padding:10px;border-bottom:1px solid var(--border,#2a303c);display:flex;align-items:center;justify-content:space-between;gap:6px">
            <div>
              <strong style="font-size:12px">Live Tuning</strong>
              <div class="as-muted" data-role="edit-count" style="font-size:11px">No pending edits</div>
            </div>
            <div style="display:inline-flex;gap:5px">
              <button type="button" class="as-btn as-btn-sm" data-act="reset-edits" disabled>Reset</button>
              <button type="button" class="as-btn as-btn-sm as-btn-primary" data-act="save-edits" disabled>Save</button>
            </div>
          </div>

          <div data-role="params-box" style="padding:8px 10px;border-bottom:1px solid var(--border,#2a303c);display:none"></div>

          <div style="padding:8px 10px;flex:1;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:8px" data-role="fields-box"></div>
        </aside>
      </div>
    </div>
  `;

  const q = (sel) => container.querySelector(sel);
  const statusPill = q('[data-role="status-pill"]');
  const genListEl = q('[data-role="gen-list"]');
  const layerListEl = q('[data-role="layer-list"]');
  const diagBox = q('[data-role="diag-box"]');
  const stageTitle = q('[data-role="stage-title"]');
  const stageMeta = q('[data-role="stage-meta"]');
  const canvasA = q('[data-role="canvas-a"]');
  const canvasB = q('[data-role="canvas-b"]');
  const paneAHead = q('[data-role="pane-a-head"]');
  const paneB = q('[data-role="pane-b"]');
  const paneBHead = q('[data-role="pane-b-head"]');
  const canvasWrap = q('[data-role="canvas-wrap"]');
  const batchWrap = q('[data-role="batch-wrap"]');
  const batchGrid = q('[data-role="batch-grid"]');
  const batchSummary = q('[data-role="batch-summary"]');
  const legendEl = q('[data-role="legend"]');
  const hoverInfoEl = q('[data-role="hover-info"]');
  const cliCmdEl = q('[data-role="cli-cmd"]');
  const seedInput = q('[data-role="seed-input"]');
  const seedBWrap = q('[data-role="seedb-wrap"]');
  const seedBInput = q('[data-role="seedb-input"]');
  const instanceInput = q('[data-role="instance-input"]');
  const viewSelect = q('[data-role="view-select"]');
  const paramsBox = q('[data-role="params-box"]');
  const fieldsBox = q('[data-role="fields-box"]');
  const editCountEl = q('[data-role="edit-count"]');
  const resetBtn = q('[data-act="reset-edits"]');
  const saveBtn = q('[data-act="save-edits"]');

  const setStatus = (text, kind = 'muted') => {
    statusPill.textContent = text;
    statusPill.className = `as-pill as-pill-${kind}`;
  };

  const activeLayerOf = (run) => {
    if (!run?.layers?.length) return null;
    const idx = layerIdx < 0 || layerIdx >= run.layers.length ? run.layers.length - 1 : layerIdx;
    return run.layers[idx];
  };

  const updateSectorButtons = () => {
    const curDepth = Number(params.depth ?? 1);
    container.querySelectorAll('[data-sector]').forEach((btn) => {
      const d = Number(btn.getAttribute('data-sector'));
      btn.classList.toggle('as-btn-primary', d === curDepth);
    });
  };

  const updateModeButtons = () => {
    container.querySelectorAll('[data-mode]').forEach((btn) => {
      const active = btn.getAttribute('data-mode') === mode;
      btn.classList.toggle('as-btn-primary', active);
    });
    seedBWrap.style.display = mode === 'compare' ? 'inline-flex' : 'none';
    paneB.style.display = mode === 'compare' ? 'flex' : 'none';
    paneAHead.style.display = mode === 'compare' ? 'block' : 'none';
    canvasWrap.style.display = mode === 'batch' ? 'none' : 'flex';
    batchWrap.style.display = mode === 'batch' ? 'flex' : 'none';
  };

  const renderGenList = () => {
    genListEl.innerHTML = '';
    for (const g of generators) {
      const active = selectedGen?.id === g.id;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `as-btn as-btn-sm${active ? ' as-btn-primary' : ''}`;
      btn.style.cssText = 'display:flex;flex-direction:column;align-items:flex-start;text-align:left;padding:7px 9px;gap:2px;width:100%';
      btn.innerHTML = `
        <span style="font-weight:600;font-size:12px">${esc(g.name)}</span>
        <span style="font-size:10.5px;opacity:0.78">${esc(g.id)} · ${g.size[0]}×${g.size[1]} · ${g.layers.length} layers</span>
      `;
      btn.addEventListener('click', () => selectGenerator(g.id));
      genListEl.appendChild(btn);
    }
  };

  const renderLayerStepper = () => {
    layerListEl.innerHTML = '';
    const trace = runA?.layers || [];
    if (!trace.length) {
      layerListEl.innerHTML = '<div class="as-muted" style="font-size:11.5px">No trace available.</div>';
      return;
    }
    const activeIdx = layerIdx < 0 || layerIdx >= trace.length ? trace.length - 1 : layerIdx;
    trace.forEach((layer, idx) => {
      const isFinal = idx === trace.length - 1;
      const selected = idx === activeIdx;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `as-btn as-btn-sm${selected ? ' as-btn-primary' : ''}`;
      btn.style.cssText = 'display:flex;align-items:center;justify-content:space-between;gap:6px;padding:5px 8px;text-align:left;width:100%';
      const featCount = (layer.canvas?.features || []).filter((f) => f.kind !== 'room').length;
      btn.innerHTML = `
        <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">
          <span style="opacity:0.6;margin-right:4px">${idx + 1}.</span>${esc(layer.id)}
        </span>
        <span style="font-size:10px;opacity:0.75;flex-shrink:0">${esc(layer.step)}${isFinal ? ' · final' : ''} (${featCount})</span>
      `;
      btn.addEventListener('click', () => {
        layerIdx = isFinal ? -1 : idx;
        renderLayerStepper();
        renderVisuals();
      });
      layerListEl.appendChild(btn);
    });
  };

  const refreshViewOptions = () => {
    const layer = activeLayerOf(runA);
    const channels = Object.keys(layer?.canvas?.channels || {}).sort();
    const prev = viewMode;
    viewSelect.innerHTML = `
      <option value="terrain">View: Terrain</option>
      <option value="regions">View: Regions</option>
      <option value="tac:sightline">Tactical: Firing Sightlines</option>
      <option value="tac:dist_entry">Tactical: Steps from Entry</option>
      <option value="tac:entry_los">Tactical: Entry LOS</option>
      ${channels.map((ch) => `<option value="ch:${esc(ch)}">Channel: ${esc(ch)}</option>`).join('')}
    `;
    if ([...viewSelect.options].some((o) => o.value === prev)) {
      viewSelect.value = prev;
    } else {
      viewMode = 'terrain';
      viewSelect.value = 'terrain';
    }
  };

  const renderDiagnostics = () => {
    if (!runA) {
      diagBox.innerHTML = '<div class="as-muted">Run a generator to inspect checks.</div>';
      return;
    }
    const layer = activeLayerOf(runA);
    const sum = summarizeCanvas(layer?.canvas);
    const failures = runA.failures || [];
    const lines = [];
    if (runA.ok) {
      lines.push(`<div style="color:#63d297;font-weight:600;margin-bottom:4px">✓ Valid (attempt ${runA.attempt}) · ${sum.hostiles} hostiles</div>`);
    } else {
      lines.push(`<div style="color:#f07178;font-weight:600;margin-bottom:4px">✗ ${esc(runA.error || 'Generation failed')}</div>`);
    }
    lines.push(`<div class="as-muted" style="margin-bottom:6px">Passable: ${sum.passable}/${sum.total} (${sum.pct}%) · Regions: ${sum.regions} · Doors: ${sum.doors}</div>`);

    const fc = Object.entries(sum.featureCounts);
    if (fc.length) {
      lines.push(`<div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:6px">${fc
        .map(([k, n]) => `<span class="as-pill as-pill-muted" style="font-size:10.5px">${esc(k)}: ${n}</span>`)
        .join('')}</div>`);
    }

    if (failures.length) {
      lines.push(`<div class="as-muted" style="font-size:10.5px;margin-top:4px">Rejected earlier attempts (${failures.length}):</div>`);
      for (const f of failures.slice(0, 6)) {
        lines.push(`<div style="font-size:10.5px;color:#e8b34a;margin-top:2px">#${f.attempt}: ${esc(f.message || f.check)}</div>`);
      }
    }
    if (Array.isArray(runA.diagnostics) && runA.diagnostics.length) {
      for (const d of runA.diagnostics) {
        lines.push(`<div style="font-size:10.5px;color:#f07178;margin-top:3px">${esc(d.rule)}: ${esc(d.message)}</div>`);
      }
    }
    diagBox.innerHTML = lines.join('');
  };

  const renderLegend = () => {
    const layer = activeLayerOf(runA);
    const kinds = [...new Set((layer?.canvas?.features || []).map((f) => f.kind).filter((k) => k !== 'room'))];
    const items = kinds.map((k) => {
      const st = featureStyle(k);
      return `<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:3px;background:${st.bg};color:${st.fg};font-weight:700;font-size:9.5px">${esc(st.tag)}</span><span>${esc(st.label)}</span></span>`;
    });
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:12px;height:12px;background:#1f5a28;border:1px solid #46d95c"></span><span>Nukage</span></span>');
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:12px;height:12px;background:#4e5f68;border:1px solid #a8c0cc"></span><span>Catwalk</span></span>');
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:12px;height:12px;background:#264466"></span><span>Mainframe</span></span>');
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:12px;height:12px;background:#463f34"></span><span>Atrium</span></span>');
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:14px;height:4px;background:#38bdf8"></span><span>Locked</span></span>');
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:14px;height:4px;background:#e8b34a"></span><span>Blast Door</span></span>');
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:14px;height:4px;background:#2dd4bf"></span><span>One-Way</span></span>');
    items.push('<span style="display:inline-flex;align-items:center;gap:5px"><span style="display:inline-block;width:14px;height:4px;background:#c084fc"></span><span>Secret</span></span>');
    legendEl.innerHTML = items.join('');
  };

  const renderVisuals = () => {
    if (!selectedGen) return;
    stageTitle.textContent = selectedGen.name;
    const activeA = activeLayerOf(runA);
    const activeIdx = runA?.layers?.length
      ? (layerIdx < 0 || layerIdx >= runA.layers.length ? runA.layers.length - 1 : layerIdx)
      : 0;
    stageMeta.textContent = activeA
      ? `${selectedGen.id} · depth ${params.depth ?? 1} · seed ${seed} (${instance}) · layer ${activeIdx + 1}/${runA.layers.length}: ${activeA.id} (${activeA.step})`
      : `${selectedGen.id} · seed ${seed}`;
    cliCmdEl.textContent = runA?.command || '';

    const drawOpts = {
      viewMode,
      showFeatures,
      showEdges,
      showGrid,
      showCoords,
      terrains: selectedGen.terrains || [],
    };

    if (activeA?.canvas) {
      paneAHead.textContent = `Seed A: ${seed} (${runA.ok ? `attempt ${runA.attempt}` : 'failed'})`;
      lastLayoutA = drawDungeonCanvas(canvasA, activeA.canvas, { ...drawOpts, hoverCell });
    }
    if (mode === 'compare') {
      const activeB = activeLayerOf(runB);
      if (activeB?.canvas) {
        paneBHead.textContent = `Seed B: ${seedB} (${runB.ok ? `attempt ${runB.attempt}` : 'failed'})`;
        drawDungeonCanvas(canvasB, activeB.canvas, drawOpts);
      }
    }
    renderDiagnostics();
    renderLegend();
  };

  const renderEditControls = () => {
    const count = edits.size;
    editCountEl.textContent = count ? `${count} pending unsaved edit${count === 1 ? '' : 's'}` : 'No pending edits';
    editCountEl.style.color = count ? '#e8b34a' : '';
    resetBtn.disabled = count === 0;
    saveBtn.disabled = count === 0;
  };

  const renderParamsAndFields = () => {
    paramsBox.innerHTML = '';
    const pEntries = Object.entries(params);
    if (pEntries.length) {
      paramsBox.style.display = 'block';
      paramsBox.innerHTML = `<div class="as-muted" style="font-size:10.5px;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:5px">Run Params</div>`;
      for (const [k, v] of pEntries) {
        const row = document.createElement('label');
        row.style.cssText = 'display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11.5px;margin-bottom:4px';
        row.innerHTML = `<span>${esc(k)}</span><input type="number" step="any" class="as-select" style="width:92px" value="${esc(v)}" />`;
        row.querySelector('input').addEventListener('change', (e) => {
          params[k] = Number(e.target.value);
          updateSectorButtons();
          scheduleRun();
        });
        paramsBox.appendChild(row);
      }
    } else {
      paramsBox.style.display = 'none';
    }
    updateSectorButtons();

    fieldsBox.innerHTML = '';
    const fields = selectedGen?.fields || [];
    if (!fields.length) {
      fieldsBox.innerHTML = '<div class="as-muted" style="font-size:11.5px">No editable fields exposed.</div>';
      return;
    }

    for (const f of fields) {
      const dirty = edits.has(f.path);
      const curVal = dirty ? edits.get(f.path) : f.value;
      const wrap = document.createElement('div');
      wrap.style.cssText = `display:flex;flex-direction:column;gap:3px;padding:6px 8px;border-radius:6px;border:1px solid ${dirty ? '#c9a24b' : 'var(--border,#252b36)'};background:${dirty ? 'rgba(201,162,75,0.08)' : 'rgba(255,255,255,0.015)'}`;
      const shortPath = f.path.replace(/^\$\./, '');
      wrap.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
          <code style="font-size:10.5px;color:${dirty ? '#e8c547' : 'var(--muted,#9aa4b2)'};word-break:break-all">${esc(shortPath)}</code>
          ${dirty ? '<span style="font-size:9.5px;color:#e8c547">edited</span>' : ''}
        </div>
        <input type="text" class="as-select as-mono" style="width:100%;font-size:11.5px;padding:4px 6px" value="${esc(curVal)}" />
      `;
      const input = wrap.querySelector('input');
      input.addEventListener('input', () => {
        const next = input.value;
        if (next === f.value) edits.delete(f.path);
        else edits.set(f.path, next);
        renderEditControls();
        scheduleRun();
      });
      fieldsBox.appendChild(wrap);
    }
    renderEditControls();
  };

  const buildRunBody = (targetSeed) => {
    const outParams = {};
    for (const [k, v] of Object.entries(params)) {
      if (selectedGen?.parameters?.[k] !== v) outParams[k] = v;
    }
    return {
      generator: selectedGen.id,
      seed: targetSeed,
      instance,
      params: outParams,
      edits: [...edits.entries()].map(([p, v]) => `${p}=${v}`),
    };
  };

  const runCurrent = async () => {
    if (!selectedGen || disposed) return;
    const token = ++runToken;
    setStatus('Running…', 'muted');
    try {
      const a = await api('/api/procgen/run', { method: 'POST', body: JSON.stringify(buildRunBody(seed)) });
      if (disposed || token !== runToken) return;
      runA = a;
      if (mode === 'compare') {
        const b = await api('/api/procgen/run', { method: 'POST', body: JSON.stringify(buildRunBody(seedB)) });
        if (disposed || token !== runToken) return;
        runB = b;
      }
      refreshViewOptions();
      renderLayerStepper();
      renderVisuals();
      setStatus(runA.ok ? `Ready · att ${runA.attempt}` : 'Check failed', runA.ok ? 'good' : 'bad');
    } catch (err) {
      if (disposed) return;
      setStatus('Error', 'bad');
      diagBox.innerHTML = `<div style="color:#f07178">${esc(err.message)}</div>`;
    }
  };

  const scheduleRun = () => {
    if (debounceTimer) clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      if (mode === 'batch') runBatch();
      else runCurrent();
    }, 260);
  };

  const runBatch = async () => {
    if (!selectedGen || batchRunning || disposed) return;
    batchRunning = true;
    batchResults = [];
    batchGrid.innerHTML = '';
    const startSeed = seed;
    const total = batchCount;
    setStatus(`Sampling ${total} seeds…`, 'muted');
    batchSummary.textContent = `Running seeds ${startSeed}..${startSeed + total - 1}…`;

    let passed = 0;
    let attemptSum = 0;

    for (let i = 0; i < total; i++) {
      if (disposed) break;
      const s = startSeed + i;
      try {
        const res = await api('/api/procgen/run', { method: 'POST', body: JSON.stringify(buildRunBody(s)) });
        if (disposed) break;
        batchResults.push({ seed: s, res });
        if (res.ok) {
          passed++;
          attemptSum += res.attempt || 1;
        }
        const finalLayer = res.layers?.[res.layers.length - 1];
        const sum = summarizeCanvas(finalLayer?.canvas);

        const card = document.createElement('div');
        card.className = 'as-panel';
        card.style.cssText = 'padding:8px;display:flex;flex-direction:column;gap:6px;cursor:pointer';
        card.innerHTML = `
          <div style="display:flex;align-items:center;justify-content:space-between;font-size:11.5px">
            <strong>Seed ${s}</strong>
            <span class="as-pill as-pill-${res.ok ? 'good' : 'bad'}" style="font-size:10px">${res.ok ? `✓ att ${res.attempt}` : '✗ fail'}</span>
          </div>
          <canvas style="width:100%;height:140px;border-radius:6px;border:1px solid var(--border,#2a303c)"></canvas>
          <div class="as-muted" style="font-size:10.5px;display:flex;justify-content:space-between">
            <span>${sum.regions} rooms · ${sum.doors} doors · ${sum.hostiles} foes</span>
            <span>${sum.pct}% open</span>
          </div>
        `;
        card.addEventListener('click', () => {
          seed = s;
          seedInput.value = String(s);
          mode = 'inspect';
          updateModeButtons();
          runA = res;
          layerIdx = -1;
          refreshViewOptions();
          renderLayerStepper();
          renderVisuals();
          ctx.navigate(`/${selectedGen.id}?seed=${seed}&instance=${encodeURIComponent(instance)}&depth=${params.depth ?? 1}`, { replace: true });
        });
        batchGrid.appendChild(card);
        if (finalLayer?.canvas) {
          drawDungeonCanvas(card.querySelector('canvas'), finalLayer.canvas, {
            viewMode,
            showFeatures,
            showEdges,
            showGrid: false,
            showCoords: false,
            terrains: selectedGen.terrains || [],
            compact: true,
          });
        }
        const meanAtt = passed ? (attemptSum / passed).toFixed(1) : '—';
        batchSummary.textContent = `${passed}/${i + 1} passed · mean attempts: ${meanAtt}`;
      } catch (err) {
        batchSummary.textContent = `Error at seed ${s}: ${err.message}`;
      }
    }
    batchRunning = false;
    setStatus(`Batch ${passed}/${total} ok`, passed === total ? 'good' : 'bad');
  };

  const selectGenerator = (id, overrides = {}) => {
    const g = generators.find((x) => x.id === id) || generators[0];
    if (!g) return;
    selectedGen = g;
    edits.clear();
    const def = DEFAULT_SEEDS[g.id] || { seed: g.recipes?.[0]?.seed ?? 42, instance: g.recipes?.[0]?.instance ?? 'sector_1' };
    seed = Number.isFinite(overrides.seed) ? overrides.seed : def.seed;
    seedB = seed + 1;
    instance = overrides.instance || def.instance;
    params = { ...(g.parameters || {}) };
    if (Number.isFinite(overrides.depth)) params.depth = overrides.depth;
    layerIdx = -1;
    hoverCell = null;

    seedInput.value = String(seed);
    seedBInput.value = String(seedB);
    instanceInput.value = instance;
    renderGenList();
    renderParamsAndFields();
    ctx.navigate(`/${g.id}?seed=${seed}&instance=${encodeURIComponent(instance)}&depth=${params.depth ?? 1}`, { replace: true });
    if (mode === 'batch') runBatch();
    else runCurrent();
  };

  const loadGenerators = async (keepSelection = false) => {
    setStatus('Loading workbench…', 'muted');
    try {
      const data = await api('/api/procgen');
      if (disposed) return;
      generators = data.generators || [];
      if (!generators.length) {
        setStatus('No generators', 'bad');
        genListEl.innerHTML = '<div class="as-muted" style="font-size:11.5px">No generators found in module.</div>';
        return;
      }
      if (keepSelection && selectedGen && generators.some((g) => g.id === selectedGen.id)) {
        selectGenerator(selectedGen.id, { seed, instance, depth: params.depth });
      } else {
        const initRoute = parseRoute(ctx.route);
        if (initRoute.mode && ['inspect', 'compare', 'batch'].includes(initRoute.mode)) {
          mode = initRoute.mode;
          updateModeButtons();
        }
        const targetId = initRoute.generatorId && generators.some((g) => g.id === initRoute.generatorId)
          ? initRoute.generatorId
          : generators[0].id;
        selectGenerator(targetId, initRoute);
      }
    } catch (err) {
      if (disposed) return;
      setStatus('Workbench offline', 'bad');
      diagBox.innerHTML = `<div style="color:#f07178">Could not reach Fireteam Workbench:<br/>${esc(err.message)}</div>`;
    }
  };

  // Event bindings
  container.querySelectorAll('[data-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      mode = btn.getAttribute('data-mode');
      updateModeButtons();
      if (mode === 'batch') runBatch();
      else runCurrent();
    });
  });

  container.querySelectorAll('[data-sector]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const depth = Number(btn.getAttribute('data-sector')) || 1;
      const targetGenId = `phobos_sector_${depth}`;
      if (generators.some((g) => g.id === targetGenId)) {
        selectGenerator(targetGenId, { seed, instance: `sector_${depth}`, depth });
      } else {
        params.depth = depth;
        instance = `sector_${depth}`;
        instanceInput.value = instance;
        renderParamsAndFields();
        if (mode === 'batch') runBatch();
        else runCurrent();
      }
    });
  });

  seedInput.addEventListener('change', () => {
    seed = Math.max(0, Math.floor(Number(seedInput.value) || 0));
    seedInput.value = String(seed);
    if (mode === 'batch') runBatch();
    else runCurrent();
  });
  seedBInput.addEventListener('change', () => {
    seedB = Math.max(0, Math.floor(Number(seedBInput.value) || 0));
    seedBInput.value = String(seedB);
    if (mode === 'compare') runCurrent();
  });
  instanceInput.addEventListener('change', () => {
    instance = instanceInput.value.trim() || 'sector_1';
    if (mode === 'batch') runBatch();
    else runCurrent();
  });
  viewSelect.addEventListener('change', () => {
    viewMode = viewSelect.value;
    if (mode === 'batch') runBatch();
    else renderVisuals();
  });

  q('[data-act="seed-prev"]').addEventListener('click', () => {
    seed = Math.max(0, seed - 1);
    seedInput.value = String(seed);
    if (mode === 'batch') runBatch();
    else runCurrent();
  });
  q('[data-act="seed-next"]').addEventListener('click', () => {
    seed += 1;
    seedInput.value = String(seed);
    if (mode === 'batch') runBatch();
    else runCurrent();
  });
  q('[data-act="seed-rand"]').addEventListener('click', () => {
    seed = Math.floor(Math.random() * 9000) + 1;
    seedInput.value = String(seed);
    if (mode === 'batch') runBatch();
    else runCurrent();
  });
  q('[data-act="layer-prev"]').addEventListener('click', () => {
    const len = runA?.layers?.length || 0;
    if (!len) return;
    const cur = layerIdx < 0 ? len - 1 : layerIdx;
    layerIdx = Math.max(0, cur - 1);
    renderLayerStepper();
    renderVisuals();
  });
  q('[data-act="layer-next"]').addEventListener('click', () => {
    const len = runA?.layers?.length || 0;
    if (!len) return;
    const cur = layerIdx < 0 ? len - 1 : layerIdx;
    layerIdx = cur + 1 >= len - 1 ? -1 : cur + 1;
    renderLayerStepper();
    renderVisuals();
  });
  q('[data-act="open-data"]').addEventListener('click', () => {
    ctx.openDataRecord('generators', selectedGen?.id);
  });
  q('[data-act="open-playtest"]').addEventListener('click', () => {
    ctx.openPlugin('rusty-tales');
  });
  q('[data-act="reload"]').addEventListener('click', () => loadGenerators(true));
  q('[data-act="copy-cmd"]').addEventListener('click', () => {
    const cmd = runA?.command || '';
    if (!cmd) return;
    navigator.clipboard?.writeText(cmd).then(() => ctx.toast('Copied tales gen command')).catch(() => {});
  });
  q('[data-role="batch-count"]').addEventListener('change', (e) => {
    batchCount = Number(e.target.value) || 12;
  });
  q('[data-act="run-batch"]').addEventListener('click', () => runBatch());

  resetBtn.addEventListener('click', () => {
    edits.clear();
    renderParamsAndFields();
    runCurrent();
  });
  saveBtn.addEventListener('click', async () => {
    if (!selectedGen || edits.size === 0) return;
    saveBtn.disabled = true;
    try {
      const res = await api('/api/procgen/save', {
        method: 'POST',
        body: JSON.stringify(buildRunBody(seed)),
      });
      if (res.ok) {
        ctx.toast(`Saved ${res.changes?.length || edits.size} change(s) to ${res.file}`);
        edits.clear();
        await loadGenerators(true);
      } else {
        ctx.toast(`Save rejected: ${res.error || 'invalid module'}`);
        saveBtn.disabled = false;
      }
    } catch (err) {
      ctx.toast(`Save failed: ${err.message}`);
      saveBtn.disabled = false;
    }
  });

  container.querySelectorAll('[data-toggle]').forEach((cb) => {
    cb.addEventListener('change', () => {
      const k = cb.getAttribute('data-toggle');
      if (k === 'features') showFeatures = cb.checked;
      if (k === 'edges') showEdges = cb.checked;
      if (k === 'grid') showGrid = cb.checked;
      if (k === 'coords') showCoords = cb.checked;
      renderVisuals();
    });
  });

  canvasA.addEventListener('mousemove', (ev) => {
    const activeA = activeLayerOf(runA);
    if (!activeA?.canvas || !lastLayoutA) return;
    const rect = canvasA.getBoundingClientRect();
    const mx = ev.clientX - rect.left;
    const my = ev.clientY - rect.top;
    const cx = Math.floor((mx - lastLayoutA.pad) / lastLayoutA.cell);
    const cy = Math.floor((my - lastLayoutA.pad) / lastLayoutA.cell);
    if (cx < 0 || cy < 0 || cx >= lastLayoutA.w || cy >= lastLayoutA.h) {
      if (hoverCell) {
        hoverCell = null;
        renderVisuals();
      }
      return;
    }
    if (hoverCell && hoverCell.x === cx && hoverCell.y === cy) return;
    hoverCell = { x: cx, y: cy };
    renderVisuals();

    const c = activeA.canvas;
    const glyph = c.rows?.[cy]?.[cx] ?? '?';
    const reg = c.regions?.[cy]?.[cx] ?? 0;
    const feats = (c.features || []).filter((f) => f.x === cx && f.y === cy).map((f) => f.kind);
    const chBits = Object.entries(c.channels || {})
      .map(([name, grid]) => `${name}=${grid[cy]?.[cx]}`)
      .slice(0, 5);
    hoverInfoEl.textContent = `[${cx},${cy}] glyph='${glyph}' region=${reg}${feats.length ? ` features=[${feats.join(',')}]` : ''}${chBits.length ? ` | ${chBits.join(' ')}` : ''}`;
  });
  canvasA.addEventListener('mouseleave', () => {
    if (hoverCell) {
      hoverCell = null;
      renderVisuals();
    }
  });

  const unsubRoute = ctx.onRouteChange?.((nextRoute) => {
    const parsed = parseRoute(nextRoute);
    if (parsed.generatorId && selectedGen?.id !== parsed.generatorId) {
      selectGenerator(parsed.generatorId, parsed);
    }
  });

  updateModeButtons();
  loadGenerators(false);

  return () => {
    disposed = true;
    if (debounceTimer) clearTimeout(debounceTimer);
    unsubRoute?.();
  };
}

// Native Data Collection hooks for `generators` in Asset Studio's Data tab.
export const collectionEditors = {
  generators: {
    renderHeaderActions(container, record, ctx) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'as-btn as-btn-sm as-btn-primary';
      btn.textContent = '🗺️ Open in Procgen Lab';
      btn.addEventListener('click', () => {
        const def = DEFAULT_SEEDS[record.id] || { seed: 42, instance: 'sector_1' };
        ctx.openPlugin('doom-procgen', `/${record.id}?seed=${def.seed}&instance=${def.instance}&depth=1`);
      });
      container.appendChild(btn);
    },

    renderExtraSections(container, record, ctx) {
      let alive = true;
      const def = DEFAULT_SEEDS[record.id] || { seed: 42, instance: 'sector_1' };
      let seed = def.seed;
      let depth = Number(record.params?.depth || 1);

      const panel = document.createElement('div');
      panel.className = 'as-panel';
      panel.style.cssText = 'margin-top:12px;padding:12px;display:flex;flex-direction:column;gap:8px';
      panel.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
          <strong style="font-size:12.5px">🗺️ Live Sector Preview (${esc(record.id)})</strong>
          <div style="display:inline-flex;align-items:center;gap:6px">
            <select class="as-select" data-role="depth-sel" style="font-size:11px">
              <option value="1" selected>Sector 1</option>
              <option value="2">Sector 2</option>
              <option value="3">Sector 3</option>
            </select>
            <button type="button" class="as-btn as-btn-sm" data-act="prev">−</button>
            <span class="as-mono" data-role="seed-lbl" style="font-size:11.5px">seed ${seed}</span>
            <button type="button" class="as-btn as-btn-sm" data-act="next">+</button>
            <button type="button" class="as-btn as-btn-sm as-btn-primary" data-act="open">Open Full Lab ↗</button>
          </div>
        </div>
        <div style="display:flex;gap:12px;align-items:flex-start;flex-wrap:wrap">
          <canvas data-role="mini" style="border:1px solid var(--border,#2e3442);border-radius:8px;width:420px;height:300px"></canvas>
          <div data-role="meta" class="as-muted" style="font-size:11.5px;line-height:1.6;flex:1;min-width:180px">Loading preview from Tales Workbench…</div>
        </div>
      `;
      container.appendChild(panel);

      const miniCanvas = panel.querySelector('[data-role="mini"]');
      const metaEl = panel.querySelector('[data-role="meta"]');
      const seedLbl = panel.querySelector('[data-role="seed-lbl"]');
      const depthSel = panel.querySelector('[data-role="depth-sel"]');

      const refresh = async () => {
        const inst = `sector_${depth}`;
        seedLbl.textContent = `seed ${seed}`;
        metaEl.textContent = `Running ${record.id} (sector ${depth}, seed ${seed})…`;
        try {
          const res = await fetch(`${ctx.apiBase}/ext/doom-procgen/api/procgen/run`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ generator: record.id, seed, instance: inst, params: depth !== 1 ? { depth } : {}, edits: [] }),
          });
          const data = await res.json();
          if (!alive) return;
          const finalLayer = data.layers?.[data.layers.length - 1];
          if (finalLayer?.canvas) {
            const recTerrains = Object.entries(record.terrain || {}).map(([name, t]) => ({ name, glyph: t.glyph, solid: Boolean(t.solid) }));
            drawDungeonCanvas(miniCanvas, finalLayer.canvas, {
              viewMode: 'terrain',
              showFeatures: true,
              showEdges: true,
              showGrid: true,
              showCoords: false,
              terrains: recTerrains,
              compact: true,
            });
            const sum = summarizeCanvas(finalLayer.canvas);
            const feats = Object.entries(sum.featureCounts).map(([k, n]) => `${k}: ${n}`).join(' · ');
            metaEl.innerHTML = `
              <div style="color:${data.ok ? '#63d297' : '#f07178'};font-weight:600">${data.ok ? `✓ Valid (attempt ${data.attempt}) · ${sum.hostiles} hostiles` : `✗ ${esc(data.error)}`}</div>
              <div>Canvas: ${finalLayer.canvas.width}×${finalLayer.canvas.height} · ${sum.pct}% open · ${sum.regions} rooms · ${sum.doors} doors</div>
              <div>Features: ${esc(feats || 'none')}</div>
              <div class="as-mono" style="margin-top:6px;font-size:10.5px;opacity:0.8">${esc(data.command || '')}</div>
            `;
          } else {
            metaEl.textContent = data.error || 'No canvas returned.';
          }
        } catch (err) {
          if (!alive) return;
          metaEl.textContent = `Preview unavailable: ${err.message}`;
        }
      };

      depthSel.addEventListener('change', () => {
        depth = Number(depthSel.value) || 1;
        refresh();
      });
      panel.querySelector('[data-act="prev"]').addEventListener('click', () => {
        seed = Math.max(0, seed - 1);
        refresh();
      });
      panel.querySelector('[data-act="next"]').addEventListener('click', () => {
        seed += 1;
        refresh();
      });
      panel.querySelector('[data-act="open"]').addEventListener('click', () => {
        ctx.openPlugin('doom-procgen', `/${record.id}?seed=${seed}&instance=sector_${depth}&depth=${depth}`);
      });

      refresh();
      return () => {
        alive = false;
      };
    },
  },
};
