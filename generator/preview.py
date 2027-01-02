"""Self-contained offline HTML5 3D Isometric + Floorplan + Jigsaw Socket Previewer."""

from __future__ import annotations

import json
from pathlib import Path

from .structure import StructureBuilder

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<title>被放逐者之图书馆 — MC 1.20.1 建筑模块与拼图接口预览器</title>
<style>
  :root {
    --bg: #0f1419;
    --panel: #171e26;
    --panel2: #121820;
    --border: #273340;
    --text: #e6edf3;
    --muted: #8b9bb0;
    --accent: #38b892;
    --jigsaw: #d946ef;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    background: var(--bg); color: var(--text); display: flex; flex-direction: column; height: 100vh; overflow: hidden;
  }
  header {
    height: 50px; padding: 0 14px; background: var(--panel); border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-shrink: 0;
  }
  .brand { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .brand h1 { margin: 0; font-size: 15px; color: var(--accent); letter-spacing: 0.4px; white-space: nowrap; }
  .picker { display: flex; align-items: center; gap: 8px; flex: 1; justify-content: flex-end; min-width: 0; }
  .picker select {
    background: #1f2933; color: var(--text); border: 1px solid var(--border);
    padding: 5px 10px; border-radius: 6px; font-size: 13px; max-width: 280px; outline: none;
  }
  .picker select:focus { border-color: var(--accent); }
  .btn {
    background: #1f2933; color: var(--text); border: 1px solid var(--border);
    padding: 5px 10px; border-radius: 6px; cursor: pointer; font-size: 12px; white-space: nowrap;
  }
  .btn:hover { border-color: var(--accent); color: var(--accent); }
  .btn.primary { background: rgba(56, 184, 146, 0.16); border-color: var(--accent); color: var(--accent); font-weight: 600; }

  .workspace { flex: 1; display: flex; min-height: 0; position: relative; }

  /* Collapsible Sidebar Drawer (hidden by default so viewport stays maximized!) */
  aside {
    width: 290px; background: var(--panel2); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; min-height: 0; flex-shrink: 0; transition: margin-left 0.18s ease;
  }
  aside.collapsed { margin-left: -290px; }
  .search-box { padding: 10px; border-bottom: 1px solid var(--border); }
  .search-box input {
    width: 100%; background: var(--panel); color: var(--text); border: 1px solid var(--border);
    padding: 6px 10px; border-radius: 6px; font-size: 12px; outline: none;
  }
  .search-box input:focus { border-color: var(--accent); }
  .cat-tree { flex: 1; overflow-y: auto; padding: 6px 8px 16px; }
  details.cat-group { margin-bottom: 6px; border: 1px solid var(--border); border-radius: 7px; background: var(--panel); overflow: hidden; }
  details.cat-group > summary {
    padding: 7px 10px; cursor: pointer; font-size: 12px; font-weight: 600; color: var(--text);
    display: flex; align-items: center; justify-content: space-between; user-select: none; list-style: none;
  }
  details.cat-group > summary::-webkit-details-marker { display: none; }
  details.cat-group > summary:hover { background: #1c2530; }
  .cat-count { font-size: 11px; color: var(--muted); background: #10161d; padding: 1px 6px; border-radius: 10px; }
  .cat-items { display: flex; flex-direction: column; padding: 4px 6px 6px; gap: 3px; border-top: 1px solid var(--border); }
  .item-btn {
    text-align: left; background: transparent; color: #c7d3e0; border: 1px solid transparent;
    padding: 5px 8px; border-radius: 5px; cursor: pointer; font-size: 12px;
    display: flex; justify-content: space-between; align-items: center; gap: 6px;
  }
  .item-btn:hover { background: #1f2933; color: #fff; }
  .item-btn.active { background: var(--accent); color: #072017; font-weight: 600; }
  .item-dim { font-size: 10px; opacity: 0.72; flex-shrink: 0; }

  main {
    flex: 1; display: grid; grid-template-columns: 1.35fr 1fr; gap: 12px; padding: 12px; min-height: 0; min-width: 0;
  }
  .card {
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
    display: flex; flex-direction: column; overflow: hidden; min-height: 0;
  }
  .card-header {
    padding: 8px 14px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    font-size: 13px;
  }
  .controls { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; font-size: 12px; color: var(--muted); }
  .controls label { display: flex; align-items: center; gap: 6px; }
  .canvas-wrap { flex: 1; position: relative; min-height: 0; }
  canvas { width: 100%; height: 100%; display: block; }
  .right-col { display: grid; grid-template-rows: 1.15fr 0.85fr; gap: 12px; min-height: 0; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { padding: 6px 8px; border-bottom: 1px solid var(--border); text-align: left; }
  th { color: var(--muted); background: #131920; position: sticky; top: 0; }
  .badge {
    display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 11px;
    background: rgba(217, 70, 239, 0.2); color: #f0abfc; border: 1px solid rgba(217, 70, 239, 0.4);
  }
  .scroll { overflow: auto; flex: 1; }
  .tooltip {
    position: absolute; bottom: 10px; left: 12px; background: rgba(10,14,18,0.88);
    border: 1px solid var(--border); border-radius: 6px; padding: 5px 10px; font-size: 12px; pointer-events: none;
  }
  #stats3d {
    font-size: 18px; padding: 8px 15px; border-radius: 8px; line-height: 1.4;
    max-width: calc(100% - 24px); pointer-events: auto; user-select: text; -webkit-user-select: text; cursor: text;
  }
</style>
</head>
<body>
<header>
  <div class="brand">
    <button class="btn primary" id="toggleSidebar" title="展开/收起左侧分类目录">☰ 分类目录</button>
    <h1>被放逐者之图书馆 · 模块预览器</h1>
  </div>
  <div class="picker">
    <select id="catSelect" title="一级分类"></select>
    <select id="modSelect" title="二级模块"></select>
    <button class="btn" id="prevMod" title="同分类上一个">◀</button>
    <button class="btn" id="nextMod" title="同分类下一个">▶</button>
  </div>
</header>
<div class="workspace">
  <aside id="sidebar" class="collapsed">
    <div class="search-box">
      <input type="text" id="searchInput" placeholder="搜索模块名或 ID（如 禁书 / 茶室 / orrery）..." />
    </div>
    <div class="cat-tree" id="catTree"></div>
  </aside>
  <main>
    <section class="card">
      <div class="card-header">
        <strong>3D 透视/剖切视图（拖拽旋转）</strong>
        <div class="controls">
          <label>Y 剖切上限: <input type="range" id="yCut" min="0" max="38" value="38" /> <span id="yCutVal">38</span></label>
          <label><input type="checkbox" id="showJigsaw" checked /> 高亮拼图方块</label>
          <button class="btn" id="resetView">重置视角</button>
        </div>
      </div>
      <div class="canvas-wrap">
        <canvas id="canvas3d"></canvas>
        <div class="tooltip" id="stats3d">拖动鼠标旋转视角，拉动 Y 剖切条查看穹顶与双层书廊内部</div>
      </div>
    </section>

    <div class="right-col">
      <section class="card">
        <div class="card-header">
          <strong>二维切片视图</strong>
          <div class="controls">
            <label>
              模式:
              <select id="sliceMode">
                <option value="y">水平平面 (Y)</option>
                <option value="z">南北剖面 (Z)</option>
              </select>
            </label>
            <label>层号: <input type="range" id="sliceIdx" min="0" max="38" value="2" /> <span id="sliceVal">2</span></label>
          </div>
        </div>
        <div class="canvas-wrap">
          <canvas id="canvas2d"></canvas>
          <div class="tooltip" id="hover2d">悬停方块查看坐标与 1.20.1 方块 ID</div>
        </div>
      </section>

      <section class="card">
        <div class="card-header">
          <strong>拼图连接口清单 (minecraft:jigsaw)</strong>
          <span id="socketCount" class="badge">0 个接口</span>
        </div>
        <div class="scroll">
          <table>
            <thead>
              <tr><th>坐标 (X,Y,Z)</th><th>朝向</th><th>接口名 / 目标</th><th>目标模板池</th><th>替换方块</th></tr>
            </thead>
            <tbody id="socketTable"></tbody>
          </table>
        </div>
      </section>
    </div>
  </main>
</div>
<script>
const MODULES = __MODULES_JSON__;

function blockColor(name) {
  if (name === "minecraft:jigsaw") return "#d946ef";
  if (name.includes("water")) return "#2b7de9";
  if (name.includes("warped")) return "#1fa39c";
  if (name.includes("crimson") || name.includes("nether_wart") || name.includes("weeping")) return "#a62c3b";
  if (name.includes("red_wool") || name.includes("red_carpet") || name.includes("red_stained") || name.includes("red_candle") || name.includes("redstone")) return "#cf3636";
  if (name.includes("purple_stained") || name.includes("amethyst") || name.includes("crying_obsidian") || name.includes("enchanting")) return "#9e5ad9";
  if (name.includes("obsidian") || name.includes("blackstone") || name.includes("black_wool")) return "#23222b";
  if (name.includes("orange_wool") || name.includes("orange_carpet")) return "#e8842c";
  if (name.includes("yellow_wool") || name.includes("yellow_carpet") || name.includes("yellow_stained") || name.includes("candle")) return "#f2d14b";
  if (name.includes("cyan_wool") || name.includes("cyan_carpet") || name.includes("cyan_stained")) return "#2b9eb3";
  if (name.includes("white_wool") || name.includes("white_carpet") || name.includes("calcite")) return "#e6e8ec";
  if (name.includes("brown_wool") || name.includes("brown_carpet")) return "#7a5234";
  if (name.includes("lapis")) return "#2a56b8";
  if (name.includes("emerald") || name.includes("bamboo") || name.includes("azalea") || name.includes("leaves") || name.includes("moss") || name.includes("fern") || name.includes("lily_pad") || name.includes("cave_vines") || name.includes("spore_blossom")) return "#3ca856";
  if (name.includes("oxidized")) return "#3c9a7c";
  if (name.includes("weathered")) return "#5ca17b";
  if (name.includes("cut_copper") || name.includes("copper")) return "#c9744d";
  if (name.includes("gold") || name.includes("gilded")) return "#e7b93c";
  if (name.includes("bookshelf")) return "#9a6338";
  if (name.includes("dark_oak")) return "#4b311e";
  if (name.includes("spruce") || name.includes("oak")) return "#7c5836";
  if (name.includes("green_stained") || name.includes("green_carpet") || name.includes("green_wool")) return "#2c8c58";
  if (name.includes("green_terracotta")) return "#455c3c";
  if (name.includes("verdant_froglight")) return "#9ef0b8";
  if (name.includes("soul_lantern") || name.includes("soul_campfire")) return "#5be2ff";
  if (name.includes("ochre_froglight") || name.includes("lantern") || name.includes("sea_lantern") || name.includes("shroomlight") || name.includes("campfire")) return "#ffdd83";
  if (name.includes("chiseled_deepslate")) return "#565d68";
  if (name.includes("polished_deepslate")) return "#474e59";
  if (name.includes("deepslate_tile")) return "#333942";
  if (name.includes("deepslate")) return "#3e444e";
  if (name.includes("iron_bars") || name.includes("chain") || name.includes("iron_block") || name.includes("anvil") || name.includes("piston")) return "#9aa4b2";
  if (name.includes("lectern") || name.includes("barrel") || name.includes("cartography") || name.includes("loom")) return "#b5844a";
  return "#7d8896";
}

function shade(hex, factor) {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.min(255, Math.max(0, Math.round(((n >> 16) & 255) * factor)));
  const g = Math.min(255, Math.max(0, Math.round(((n >> 8) & 255) * factor)));
  const b = Math.min(255, Math.max(0, Math.round((n & 255) * factor)));
  return `rgb(${r},${g},${b})`;
}

// Group modules by primary category
const CAT_ORDER = [];
const CAT_MAP = new Map();
MODULES.forEach((m, idx) => {
  if (!CAT_MAP.has(m.category)) {
    CAT_ORDER.push(m.category);
    CAT_MAP.set(m.category, []);
  }
  CAT_MAP.get(m.category).push({ idx, mod: m });
});

let currentIdx = 0;
let yaw = 0.65, pitch = 0.48;
let dragging = false, lastX = 0, lastY = 0;
let sliceGrid = new Map();

const sidebarEl = document.getElementById("sidebar");
const toggleBtn = document.getElementById("toggleSidebar");
const catSelectEl = document.getElementById("catSelect");
const modSelectEl = document.getElementById("modSelect");
const searchInputEl = document.getElementById("searchInput");
const catTreeEl = document.getElementById("catTree");
const yCutEl = document.getElementById("yCut");
const yCutVal = document.getElementById("yCutVal");
const showJigsawEl = document.getElementById("showJigsaw");
const sliceModeEl = document.getElementById("sliceMode");
const sliceIdxEl = document.getElementById("sliceIdx");
const sliceVal = document.getElementById("sliceVal");
const c3d = document.getElementById("canvas3d");
const c2d = document.getElementById("canvas2d");

toggleBtn.textContent = `☰ 分类目录 (${MODULES.length})`;
toggleBtn.onclick = () => {
  sidebarEl.classList.toggle("collapsed");
  setTimeout(renderAll, 200);
};

// Populate primary category dropdown
CAT_ORDER.forEach(cat => {
  const opt = document.createElement("option");
  opt.value = cat;
  opt.textContent = `${cat} (${CAT_MAP.get(cat).length})`;
  catSelectEl.appendChild(opt);
});

function populateModSelect(cat, selectedIdx) {
  modSelectEl.innerHTML = "";
  const list = CAT_MAP.get(cat) || [];
  list.forEach(({ idx, mod }) => {
    const opt = document.createElement("option");
    opt.value = String(idx);
    opt.textContent = `${mod.label} (${mod.size.join("×")})`;
    if (idx === selectedIdx) opt.selected = true;
    modSelectEl.appendChild(opt);
  });
}

function renderSidebarTree(filterText = "") {
  const q = filterText.trim().toLowerCase();
  catTreeEl.innerHTML = "";
  CAT_ORDER.forEach(cat => {
    const list = CAT_MAP.get(cat).filter(({ mod }) =>
      !q || mod.label.toLowerCase().includes(q) || mod.name.toLowerCase().includes(q) || cat.toLowerCase().includes(q)
    );
    if (!list.length) return;
    const det = document.createElement("details");
    det.className = "cat-group";
    if (q || list.some(x => x.idx === currentIdx)) det.open = true;
    const sum = document.createElement("summary");
    sum.innerHTML = `<span>${cat}</span><span class="cat-count">${list.length}</span>`;
    det.appendChild(sum);
    const items = document.createElement("div");
    items.className = "cat-items";
    list.forEach(({ idx, mod }) => {
      const btn = document.createElement("button");
      btn.className = "item-btn" + (idx === currentIdx ? " active" : "");
      btn.innerHTML = `<span>${mod.label}</span><span class="item-dim">${mod.size.join("×")}</span>`;
      btn.onclick = () => selectModule(idx);
      items.appendChild(btn);
    });
    det.appendChild(items);
    catTreeEl.appendChild(det);
  });
}

function selectModule(idx) {
  currentIdx = idx;
  const mod = MODULES[idx];
  catSelectEl.value = mod.category;
  populateModSelect(mod.category, idx);
  renderSidebarTree(searchInputEl.value);
  yCutEl.max = mod.size[1] - 1;
  yCutEl.value = mod.size[1] - 1;
  yCutVal.textContent = yCutEl.value;
  updateSliceRange();
  renderSockets();
  renderAll();
}

catSelectEl.onchange = () => {
  const list = CAT_MAP.get(catSelectEl.value) || [];
  if (list.length) selectModule(list[0].idx);
};
modSelectEl.onchange = () => selectModule(parseInt(modSelectEl.value, 10));
document.getElementById("prevMod").onclick = () => {
  const list = CAT_MAP.get(MODULES[currentIdx].category);
  const pos = list.findIndex(x => x.idx === currentIdx);
  selectModule(list[(pos - 1 + list.length) % list.length].idx);
};
document.getElementById("nextMod").onclick = () => {
  const list = CAT_MAP.get(MODULES[currentIdx].category);
  const pos = list.findIndex(x => x.idx === currentIdx);
  selectModule(list[(pos + 1) % list.length].idx);
};
searchInputEl.oninput = () => renderSidebarTree(searchInputEl.value);

function updateSliceRange() {
  const mod = MODULES[currentIdx];
  const mode = sliceModeEl.value;
  const maxVal = mode === "y" ? mod.size[1] - 1 : mod.size[2] - 1;
  sliceIdxEl.max = maxVal;
  sliceIdxEl.value = mode === "y" ? Math.min(2, maxVal) : Math.floor(maxVal / 2);
  sliceVal.textContent = sliceIdxEl.value;
}

function renderSockets() {
  const mod = MODULES[currentIdx];
  document.getElementById("socketCount").textContent = `${mod.sockets.length} 个接口`;
  const tbody = document.getElementById("socketTable");
  tbody.innerHTML = mod.sockets.map(s => `
    <tr>
      <td><code>(${s.pos.join(", ")})</code></td>
      <td><span class="badge">${s.orientation}</span></td>
      <td><code>${s.name.replace("wanderers_library:", "")}</code></td>
      <td><code>${s.pool.replace("wanderers_library:", "")}</code></td>
      <td><code>${s.final_state.replace("minecraft:", "")}</code></td>
    </tr>
  `).join("");
}

function resizeCanvas(cv) {
  const rect = cv.parentElement.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  cv.width = Math.max(1, Math.floor(rect.width * dpr));
  cv.height = Math.max(1, Math.floor(rect.height * dpr));
  return { w: cv.width, h: cv.height, dpr };
}

function render3D() {
  const { w, h, dpr } = resizeCanvas(c3d);
  const ctx = c3d.getContext("2d");
  ctx.clearRect(0, 0, w, h);

  const mod = MODULES[currentIdx];
  const [sx, sy, sz] = mod.size;
  const yCut = parseInt(yCutEl.value, 10);
  const hiJigsaw = showJigsawEl.checked;
  const cx = (sx - 1) / 2, cy = (sy - 1) / 2, cz = (sz - 1) / 2;

  const cosY = Math.cos(yaw), sinY = Math.sin(yaw);
  const cosP = Math.cos(pitch), sinP = Math.sin(pitch);
  const span = Math.max(sx, sy, sz) * 1.35;
  const scale = Math.min(w, h) / span;

  const occ = new Uint8Array(sx * sy * sz);
  for (const [x, y, z] of mod.voxels) {
    if (y <= yCut) occ[x + sx * (z + sz * y)] = 1;
  }
  const visible = [];
  for (const [x, y, z, pid] of mod.voxels) {
    if (y > yCut) continue;
    const isJig = mod.palette[pid] === "minecraft:jigsaw";
    if (!isJig) {
      const hidden =
        x > 0 && x < sx - 1 && y > 0 && y < yCut && z > 0 && z < sz - 1 &&
        occ[(x+1) + sx*(z + sz*y)] && occ[(x-1) + sx*(z + sz*y)] &&
        occ[x + sx*((z+1) + sz*y)] && occ[x + sx*((z-1) + sz*y)] &&
        occ[x + sx*(z + sz*(y+1))] && occ[x + sx*(z + sz*(y-1))];
      if (hidden) continue;
    }
    const dx = x - cx, dy = y - cy, dz = z - cz;
    const rx = dx * cosY - dz * sinY;
    const rz = dx * sinY + dz * cosY;
    const ry = dy * cosP - rz * sinP;
    const depth = dy * sinP + rz * cosP;
    visible.push({ px: w / 2 + rx * scale, py: h / 2 - ry * scale, depth, pid, isJig, y });
  }
  visible.sort((a, b) => a.depth - b.depth);

  const szPx = Math.max(2 * dpr, scale * 0.92);
  for (const v of visible) {
    const col = blockColor(mod.palette[v.pid]);
    const bright = 0.72 + 0.32 * (v.y / Math.max(1, sy - 1));
    ctx.fillStyle = v.isJig && hiJigsaw ? "#f0abfc" : shade(col, bright);
    const s = v.isJig && hiJigsaw ? szPx * 1.45 : szPx;
    ctx.fillRect(v.px - s / 2, v.py - s / 2, s, s);
    if (v.isJig && hiJigsaw) {
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 1.5 * dpr;
      ctx.strokeRect(v.px - s / 2, v.py - s / 2, s, s);
    }
  }
  document.getElementById("stats3d").textContent =
    `[${mod.category}] ${mod.label} (${mod.name}) | 尺寸 ${sx}×${sy}×${sz} | 实心方块 ${mod.voxels.length.toLocaleString()} | 绘制表面 ${visible.length.toLocaleString()}`;
}

function render2D() {
  const { w, h, dpr } = resizeCanvas(c2d);
  const ctx = c2d.getContext("2d");
  ctx.clearRect(0, 0, w, h);

  const mod = MODULES[currentIdx];
  const [sx, sy, sz] = mod.size;
  const mode = sliceModeEl.value;
  const idx = parseInt(sliceIdxEl.value, 10);
  const cols = sx;
  const rows = mode === "y" ? sz : sy;
  const pad = 16 * dpr;
  const cell = Math.floor(Math.min((w - pad * 2) / cols, (h - pad * 2) / rows));
  const ox = Math.floor((w - cols * cell) / 2);
  const oy = Math.floor((h - rows * cell) / 2);

  sliceGrid.clear();
  sliceGrid.meta = { ox, oy, cell, cols, rows, mode, idx, sx, sy, sz };

  ctx.fillStyle = "#121820";
  ctx.fillRect(ox, oy, cols * cell, rows * cell);

  for (const [x, y, z, pid] of mod.voxels) {
    if (mode === "y" && y !== idx) continue;
    if (mode === "z" && z !== idx) continue;
    const gx = x;
    const gy = mode === "y" ? z : (sy - 1 - y);
    const name = mod.palette[pid];
    ctx.fillStyle = blockColor(name);
    ctx.fillRect(ox + gx * cell, oy + gy * cell, cell, cell);
    if (name === "minecraft:jigsaw") {
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 2 * dpr;
      ctx.strokeRect(ox + gx * cell + 1, oy + gy * cell + 1, cell - 2, cell - 2);
    }
    sliceGrid.set(`${gx},${gy}`, { x, y, z, name });
  }
}

function renderAll() { render3D(); render2D(); }

c3d.addEventListener("mousedown", e => { dragging = true; lastX = e.clientX; lastY = e.clientY; });
window.addEventListener("mouseup", () => dragging = false);
window.addEventListener("mousemove", e => {
  if (!dragging) return;
  yaw += (e.clientX - lastX) * 0.01;
  pitch = Math.max(-1.3, Math.min(1.3, pitch + (e.clientY - lastY) * 0.01));
  lastX = e.clientX; lastY = e.clientY;
  render3D();
});
c2d.addEventListener("mousemove", e => {
  const m = sliceGrid.meta;
  if (!m) return;
  const rect = c2d.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const px = (e.clientX - rect.left) * dpr;
  const py = (e.clientY - rect.top) * dpr;
  const gx = Math.floor((px - m.ox) / m.cell);
  const gy = Math.floor((py - m.oy) / m.cell);
  const hit = sliceGrid.get(`${gx},${gy}`);
  const tip = document.getElementById("hover2d");
  if (hit) {
    tip.textContent = `(${hit.x}, ${hit.y}, ${hit.z}) → ${hit.name}`;
  } else if (gx >= 0 && gx < m.cols && gy >= 0 && gy < m.rows) {
    const ry = m.mode === "y" ? m.idx : (m.sy - 1 - gy);
    const rz = m.mode === "y" ? gy : m.idx;
    tip.textContent = `(${gx}, ${ry}, ${rz}) → air / empty`;
  }
});

yCutEl.oninput = () => { yCutVal.textContent = yCutEl.value; render3D(); };
showJigsawEl.onchange = render3D;
sliceModeEl.onchange = () => { updateSliceRange(); render2D(); };
sliceIdxEl.oninput = () => { sliceVal.textContent = sliceIdxEl.value; render2D(); };
document.getElementById("resetView").onclick = () => { yaw = 0.65; pitch = 0.48; render3D(); };
window.addEventListener("resize", renderAll);

selectModule(0);
</script>
</body>
</html>
"""

MODULE_LABELS = {
    # 1. 中央大厅 (2)
    "hall/grand_reading_room": "中央穹顶阅读大厅（主厅）",
    "hall/grand_reading_room_secondary": "中央穹顶阅读大厅（副厅）",
    # 2. 普通区中型枢纽 (9)
    "hubs/spiral_stair_atrium": "旋转楼梯与滑轮书架塔",
    "hubs/suspension_bridge_chasm": "悬空吊桥与悬浮阅读台",
    "hubs/escher_inverted_vault": "非欧倒悬书库与反转梯",
    "hubs/reading_atrium": "阅读中庭（八桌二十四座）",
    "hubs/library_reception": "图书馆前台（接待台与检索卡柜）",
    "hubs/scriptorium_bindery": "抄写与装订工坊",
    "hubs/cartography_orrery": "星象与地图室（悬浮浑天仪）",
    "hubs/tea_room_lounge": "茶室与旅人休息区",
    "hubs/bookshop_salon": "书店沙龙阶梯讲堂",
    # 3. 禁书区中型结构 (4)
    "restricted/prison_containment": "违禁旅客关押区",
    "restricted/guard_quarters": "禁书区守卫休息室",
    "restricted/mechanism_chamber": "封印发条机关室",
    "restricted/chains_iron_storage": "铁栅栏与锁链储存室",
    # 4. 植物中庭与栈桥 (12)
    "courtyards/cons_ancient_oak_walk": "古秘境温室·盘根古树水院（可步入）",
    "courtyards/cons_weeping_ruins_scenic": "古秘境温室·苔石残拱垂藤院（观景）",
    "courtyards/cons_terraced_cascade_walk": "古秘境温室·三叠花台凉棚院（可步入）",
    "courtyards/cons_floating_arbor_scenic": "古秘境温室·双层悬链浮空树岛（观景）",
    "courtyards/fungal_twin_spires_walk": "菌光深渊·双生巨菌晶簇院（可步入）",
    "courtyards/fungal_crimson_geode_scenic": "菌光深渊·绯红巨伞紫晶陨坑（观景）",
    "courtyards/fungal_warped_lagoon_walk": "菌光深渊·荧光泻湖菌木栈院（可步入）",
    "courtyards/fungal_floating_spores_scenic": "菌光深渊·双层悬空孢子菌岛（观景）",
    "courtyards/cloister_fountain_walk": "古典修道院·氧化铜喷泉翠竹庭（可步入）",
    "courtyards/cloister_bamboo_pavilion_scenic": "古典修道院·静水环竹铜檐观星亭（观景）",
    "courtyards/bridge_n": "悬空花园连接栈桥（北侧拱门）",
    "courtyards/bridge_s": "悬空花园连接栈桥（南侧拱门）",
    # 5. 标准书廊与门径厅 (12)
    "corridors/ground_hub_bridge": "底层枢纽引桥连廊",
    "corridors/gallery_hub_bridge": "二层枢纽引桥回廊",
    "corridors/ground_hub_link": "中型枢纽互联专廊",
    "corridors/ground_reading_corridor": "底层观景阅读走廊",
    "corridors/ground_portal_hall": "底层门径传送门廊（四门错落）",
    "corridors/ground_straight": "底层无尽书廊直廊",
    "corridors/ground_corner": "底层书廊直角转角亭",
    "corridors/ground_tjunction": "底层书廊丁字分岔亭",
    "corridors/ground_crossroad": "底层书廊十字星象亭",
    "corridors/gallery_straight": "二层空中书廊直廊",
    "corridors/gallery_corner": "二层空中书廊转角亭",
    "corridors/gallery_crossroad": "二层空中书廊十字亭",
    # 6. 完整 47×47 宏瓦片 (8)
    "tiles/portal_nexus_tile": "宏瓦片·门径十字总枢（八扇门径）",
    "tiles/grand_hall_tile": "宏瓦片·中央穹顶阅读大厅",
    "tiles/spiral_hub_tile": "宏瓦片·旋转楼梯与滑轮书架塔",
    "tiles/bridge_hub_tile": "宏瓦片·悬空吊桥与悬浮阅读台",
    "tiles/escher_hub_tile": "宏瓦片·非欧倒悬书库与反转梯",
    "tiles/reading_hub_tile": "宏瓦片·阅读中庭",
    "tiles/stacks_grid_tile": "宏瓦片·双层无尽书廊网格（南北阅读廊）",
    "tiles/stacks_grid_tile_ew": "宏瓦片·双层无尽书廊网格（东西阅读廊）",
    # 7. 宏网格房间核心
    "hall/librarians_outpost": "中央大厅变体·馆员岗哨与管理处",
    "hall/undercroft_grand_hall": "旧馆中央大厅·腐朽木构穹顶大厅",
    "hall/modern_grand_hall": "现代馆中央大厅·纯白柱阵大阅览厅",
    "modern/silent_study_pods": "玻璃静音自习舱",
    "modern/catalog_terminal_hall": "检索终端与数字档案厅",
    "modern/stepped_lecture_hall": "纯白阶梯报告与视听厅",
    "modern/dishu_iconography_gallery": "《地书》符号艺术展厅",
    "rooms/grand_hall_core": "核心房·中央穹顶阅读大厅",
    "rooms/outpost_hall_core": "核心房·馆员岗哨与管理处",
    "rooms/uc_grand_hall_core": "旧馆核心房·腐朽木构中央大厅",
    "rooms/mod_grand_hall_core": "现代馆核心房·纯白柱阵大阅览厅",
    "rooms/mod_pods_core": "现代馆核心房·玻璃静音自习舱",
    "rooms/mod_terminal_core": "现代馆核心房·检索终端与数字档案厅",
    "rooms/mod_lecture_core": "现代馆核心房·纯白阶梯报告与视听厅",
    "rooms/mod_gallery_core": "现代馆核心房·《地书》符号艺术展厅",
    "rooms/modern_stacks_core": "现代馆核心房·全景玻璃十字书库岛",
    "courtyards/room_single_office": "中庭功能室·单人办公室",
    "courtyards/room_quad_office": "中庭功能室·四人办公室",
    "courtyards/room_dense_study": "中庭功能室·集中自习室与读书区",
    "courtyards/room_tea_house": "中庭功能室·静谧茶室",
    "courtyards/room_lecture_hall": "中庭功能室·阶梯教室",
    "courtyards/room_bridge_n": "功能室封闭连桥（北连走廊）",
    "courtyards/room_bridge_e": "功能室封闭连桥（东连走廊）",
    "courtyards/room_bridge_s": "功能室封闭连桥（南连走廊）",
    "courtyards/room_bridge_w": "功能室封闭连桥（西连走廊）",
    "courtyards/mod_zen_birch": "现代馆悬空观景井·纯白枯山水白桦浮岛",
    "courtyards/mod_mirror_pool": "现代馆悬空观景井·纯白镜面水景浮岛",
    "courtyards/mod_dishu_monolith": "现代馆悬空观景井·《地书》纯白雕塑方碑",
    "courtyards/mod_glass_conservatory": "现代馆悬空观景井·极简白玻璃悬空温室",
    "rooms/spiral_hub_core": "核心房·旋转楼梯与滑轮书架塔",
    "rooms/bridge_hub_core": "核心房·悬空吊桥与悬浮阅读台",
    "rooms/escher_hub_core": "核心房·非欧倒悬书库与反转梯",
    "rooms/reading_hub_core": "核心房·阅读中庭",
    "rooms/reception_hub_core": "核心房·图书馆前台",
    "rooms/scriptorium_hub_core": "核心房·抄写与装订工坊",
    "rooms/orrery_hub_core": "核心房·星象与地图室",
    "rooms/tea_hub_core": "核心房·茶室与旅人休息区",
    "rooms/salon_hub_core": "核心房·书店沙龙阶梯讲堂",
    "rooms/portal_nexus_core": "核心房·门径枢纽双层十字厅",
    "rooms/rest_prison_core": "禁书核心房·违禁旅客关押区",
    "rooms/rest_guard_core": "禁书核心房·守卫休息室",
    "rooms/rest_mech_core": "禁书核心房·封印发条机关室",
    "rooms/rest_chains_core": "禁书核心房·铁栅栏与锁链储存室",
    "rooms/restricted_vault_core": "禁书核心房·黑石铁栅双层十字厅",
    # 8. 拼图基础封端与错层井口
    "caps/ground_arch_window": "底层拼图封端·翡翠彩绘花窗龛",
    "caps/ground_arch_bookshelf": "底层拼图封端·通顶藏书讲台龛",
    "caps/gallery_arch_alcove": "二层拼图封端·回廊突窗研读龛",
    "maze/stair_hatch": "错层连通·秘阁登楼木梯井口",
}

_DIR_CN = {"n": "北翼", "e": "东翼", "s": "南翼", "w": "西翼"}
_CAP_DIR_CN = {"n": "封北口", "e": "封东口", "s": "封南口", "w": "封西口"}
_TRANS_DIR_CN = {"n": "北侧接普通区", "e": "东侧接普通区", "s": "南侧接普通区", "w": "西侧接普通区"}

_MAZE_MASK_CN = {
    1: ("封端登楼秘阁（北口）", "凌空观景尽头廊（北口）"),
    2: ("封端登楼秘阁（东口）", "凌空观景尽头廊（东口）"),
    4: ("封端登楼秘阁（南口）", "凌空观景尽头廊（南口）"),
    8: ("封端登楼秘阁（西口）", "凌空观景尽头廊（西口）"),
    3: ("直角转角书廊（东北弯）", "凌空直角折桥（东北弯）"),
    6: ("直角转角书廊（东南弯）", "凌空直角折桥（东南弯）"),
    9: ("直角转角书廊（西北弯）", "凌空直角折桥（西北弯）"),
    12: ("直角转角书廊（西南弯）", "凌空直角折桥（西南弯）"),
    5: ("贯通阅读长廊（南北向）", "凌空直通长桥（南北向）"),
    10: ("贯通无尽书廊（东西向）", "凌空直通长桥（东西向）"),
    7: ("丁字分岔书廊（北东南通）", "凌空丁字岔桥（北东南通）"),
    11: ("丁字分岔书廊（东西北通）", "凌空丁字岔桥（东西北通）"),
    13: ("丁字分岔书廊（南北西通）", "凌空丁字岔桥（南北西通）"),
    14: ("丁字分岔书廊（东西南通）", "凌空丁字岔桥（东西南通）"),
    15: ("四向十字交汇书廊", "凌空四向十字长桥"),
}


def resolve_module_label(key: str) -> str:
    """Return a formal Chinese architectural name for EVERY structure template in the project."""
    if key in MODULE_LABELS:
        return MODULE_LABELS[key]

    # 双层错层迷宫瓦片 (maze/f1_m01..15, f2_m01..15, *_s)
    if key == "maze/f1_m05_s":
        return "底层迷宫·曲折蛇形折廊（南北向·西折）"
    if key == "maze/f1_m10_s":
        return "底层迷宫·曲折蛇形折廊（东西向·北折）"
    if key == "maze/f2_m05_s":
        return "二层廊桥·凌空蛇形折桥（南北向·东折）"
    if key == "maze/f2_m10_s":
        return "二层廊桥·凌空蛇形折桥（东西向·南折）"
    if key.startswith("maze/f1_m") or key.startswith("maze/f2_m"):
        is_f1 = key.startswith("maze/f1_m")
        mask = int(key.split("_m", 1)[1])
        f1_name, f2_name = _MAZE_MASK_CN[mask]
        return f"底层迷宫·{f1_name}" if is_f1 else f"二层廊桥·{f2_name}"

    # 风格过渡关卡走廊 (arms/trans_*)
    if key.startswith("arms/trans_"):
        body = key[len("arms/trans_"):]  # e.g. g13_n
        tier, d = body.split("_", 1)
        d_cn = _TRANS_DIR_CN[d]
        tier_map = {
            "g13": "底层过渡关卡廊·短段13格",
            "g19": "底层过渡关卡廊·长段19格",
            "u13": "二层过渡关卡桥·短段13格",
            "u20": "二层过渡关卡桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 禁书区黑石走廊 (arms/rest_*)
    if key.startswith("arms/rest_"):
        body = key[len("arms/rest_"):]
        tier, d = body.split("_", 1)
        d_cn = _DIR_CN[d]
        tier_map = {
            "g13": "禁书底层铁栅书廊·短段13格",
            "g19": "禁书底层铁栅书廊·长段19格",
            "u13": "禁书二层黑石廊桥·短段13格",
            "u20": "禁书二层黑石廊桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 旧馆自然侵蚀过渡走廊 (arms/uc_trans_*)
    if key.startswith("arms/uc_trans_"):
        body = key[len("arms/uc_trans_"):]
        tier, d = body.split("_", 1)
        d_cn = _TRANS_DIR_CN[d]
        tier_map = {
            "g13": "旧馆底层藤蔓侵蚀过渡廊·短段13格",
            "g19": "旧馆底层藤蔓侵蚀过渡廊·长段19格",
            "u13": "旧馆二层藤蔓侵蚀过渡桥·短段13格",
            "u20": "旧馆二层藤蔓侵蚀过渡桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 旧馆腐朽木走廊 (arms/uc_*)
    if key.startswith("arms/uc_"):
        body = key[len("arms/uc_"):]
        tier, d = body.split("_", 1)
        d_cn = _DIR_CN[d]
        tier_map = {
            "g6": "旧馆大厅底层木廊臂·6格",
            "u6": "旧馆大厅二层木廊桥·6格",
            "g13": "旧馆底层废墟木书廊·短段13格",
            "g19": "旧馆底层废墟木书廊·长段19格",
            "u13": "旧馆二层残破木廊桥·短段13格",
            "u20": "旧馆二层残破木廊桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 现代馆材质渐变过渡走廊 (arms/mod_trans_*)
    if key.startswith("arms/mod_trans_"):
        body = key[len("arms/mod_trans_"):]
        tier, d = body.split("_", 1)
        d_cn = _TRANS_DIR_CN[d]
        tier_map = {
            "g13": "现代馆底层材质渐变过渡廊·短段13格",
            "g19": "现代馆底层材质渐变过渡廊·长段19格",
            "u13": "现代馆二层材质渐变过渡桥·短段13格",
            "u20": "现代馆二层材质渐变过渡桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 现代馆非落地窗雕纹书架连廊 (arms/mod_books_*)
    if key.startswith("arms/mod_books_"):
        body = key[len("arms/mod_books_"):]
        tier, d = body.split("_", 1)
        d_cn = _DIR_CN[d]
        tier_map = {
            "g6": "现代馆大厅底层非落地窗雕纹书架廊臂·6格",
            "u6": "现代馆大厅二层非落地窗雕纹书架廊桥·6格",
            "g13": "现代馆底层非落地窗雕纹书架连廊·短段13格",
            "g19": "现代馆底层非落地窗雕纹书架连廊·长段19格",
            "u13": "现代馆二层非落地窗雕纹书架廊桥·短段13格",
            "u20": "现代馆二层非落地窗雕纹书架廊桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 现代馆无窗艺术展览走廊 (arms/mod_art_*)
    if key.startswith("arms/mod_art_"):
        body = key[len("arms/mod_art_"):]
        tier, d = body.split("_", 1)
        d_cn = _DIR_CN[d]
        tier_map = {
            "g6": "现代馆大厅底层无窗艺术展览廊臂·6格",
            "u6": "现代馆大厅二层无窗艺术展览廊桥·6格",
            "g13": "现代馆底层无窗艺术展览走廊·短段13格",
            "g19": "现代馆底层无窗艺术展览走廊·长段19格",
            "u13": "现代馆二层无窗艺术展览廊桥·短段13格",
            "u20": "现代馆二层无窗艺术展览廊桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 现代馆全景白玻璃连廊 (arms/mod_*)
    if key.startswith("arms/mod_"):
        body = key[len("arms/mod_"):]
        tier, d = body.split("_", 1)
        d_cn = _DIR_CN[d]
        tier_map = {
            "g6": "现代馆大厅底层白玻璃廊臂·6格",
            "u6": "现代馆大厅二层白玻璃廊桥·6格",
            "g13": "现代馆底层全景白玻璃连廊·短段13格",
            "g19": "现代馆底层全景白玻璃连廊·长段19格",
            "u13": "现代馆二层全景白玻璃廊桥·短段13格",
            "u20": "现代馆二层全景白玻璃廊桥·长段20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 普通区定向连接臂 (arms/g6_*, u6_*, g13_*, u13_*, u20_*, g19_*)
    if key.startswith("arms/"):
        body = key[len("arms/"):]
        if body.startswith("g19_portal_"):
            d = body.rsplit("_", 1)[1]
            return f"门径总枢底层传送门廊臂·19格（{_DIR_CN[d]}）"
        if body.startswith("g19_read_"):
            d = body.rsplit("_", 1)[1]
            return f"门径总枢底层阅读长廊臂·19格（{_DIR_CN[d]}）"
        tier, d = body.split("_", 1)
        d_cn = _DIR_CN[d]
        if tier == "g13":
            kind = "枢纽底层观景阅读廊臂·13格" if d in ("e", "w") else "枢纽底层无尽书廊臂·13格"
            return f"{kind}（{d_cn}）"
        tier_map = {
            "g6": "大厅底层短接书廊臂·6格",
            "u6": "大厅二层短接廊桥臂·6格",
            "u13": "枢纽二层空中廊桥臂·13格",
            "u20": "门径总枢二层空中长桥臂·20格",
        }
        return f"{tier_map[tier]}（{d_cn}）"

    # 预烘焙定向封端 (caps_baked/*)
    if key.startswith("caps_baked/"):
        body = key[len("caps_baked/"):]
        prefix, d = body.rsplit("_", 1)
        d_cn = _CAP_DIR_CN[d]
        cap_map = {
            "g_win": "底层定向封端·翡翠彩绘花窗龛",
            "g_book": "底层定向封端·通顶藏书讲台龛",
            "u_cap": "二层定向封端·回廊突窗研读龛",
            "rest_g_cap": "禁书底层封端·符文铁栅封门",
            "rest_u_cap": "禁书二层封端·黑石红窗封门",
            "uc_g_cap": "旧馆底层封端·红树根封堵残墙",
            "uc_u_cap": "旧馆二层封端·残木藤蔓封门",
            "mod_g_cap": "现代馆底层封端·全景白玻璃观景窗",
            "mod_u_cap": "现代馆二层封端·全景白玻璃观景窗",
        }
        return f"{cap_map[prefix]}（{d_cn}）"

    return key


def _classify_module(key: str) -> tuple[int, str]:
    """Return (sort_order, Chinese category label) for clean two-level preview grouping."""
    if key.startswith("hall/"):
        return (1, "中央大厅")
    if key.startswith("hubs/"):
        return (2, "普通区中型枢纽")
    if key.startswith("restricted/"):
        return (3, "禁书区中型结构")
    if key.startswith("undercroft/"):
        return (4, "被遗忘的旧馆·中型结构")
    if key.startswith("modern/"):
        return (5, "纯白翼区 / 现代馆")
    if key.startswith("courtyards/"):
        return (5, "植物中庭与栈桥")
    if key.startswith("arms/trans_") or key.startswith("arms/uc_trans_"):
        return (6, "风格过渡走廊")
    if key.startswith("arms/rest_"):
        return (7, "禁书区黑石走廊")
    if key.startswith("arms/uc_"):
        return (8, "旧馆废墟木走廊")
    if key.startswith("corridors/"):
        return (9, "标准书廊与门径厅")
    if key.startswith("maze/"):
        return (8, "双层错层迷宫瓦片")
    if key.startswith("tiles/"):
        return (9, "完整 47×47 宏瓦片")
    if key.startswith("rooms/"):
        return (10, "宏网格房间核心")
    if key.startswith("arms/"):
        return (11, "普通区定向连接臂")
    if key.startswith("caps/") or key.startswith("caps_baked/"):
        return (12, "封端花窗与铁栅封门")
    return (99, "其他模块")


def generate_preview_html(structures: dict[str, StructureBuilder], out_path: Path) -> None:
    items = sorted(structures.items(), key=lambda kv: (_classify_module(kv[0])[0], kv[0]))
    payload = []
    for key, sb in items:
        _, category = _classify_module(key)
        data = sb.export_compact_json()
        data["category"] = category
        data["label"] = resolve_module_label(key)
        payload.append(data)
    html = HTML_TEMPLATE.replace("__MODULES_JSON__", json.dumps(payload, ensure_ascii=False))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
