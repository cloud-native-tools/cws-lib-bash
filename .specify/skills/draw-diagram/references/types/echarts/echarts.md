# Apache ECharts Data Visualization Skill

Create data visualizations using Apache ECharts, output as a self-contained HTML file that can be opened directly in any modern browser.

## Core Principles

### 1. Configuration-Driven Design
ECharts uses a declarative `option` object to configure charts. Every visualization starts from understanding the data and mapping it to the appropriate `option` structure. Focus on clear data-to-visual mappings.

### 2. Self-Contained Output
The output must be a **single HTML file** with all ECharts configuration and styles inline. No external dependencies beyond the pinned ECharts script. The file should work by simply opening in a browser.

**Version pinning & offline reproducibility**: always load a **pinned** ECharts version (e.g. `echarts@5.6.0`), never a floating `echarts@5` tag — floating tags break reproducibility (CDN behavior, ECharts changes). For **offline-critical or long-lived deliverables, the local copy must be REAL**: place `vendor/echarts.min.js` into the deliverable (use `.specify/scripts/vendor-echarts.sh <dir>` which downloads and verifies the file) — never ship a loader that references a file you did not actually place, and never ship an empty `vendor/` stub (it renders a blank canvas offline). The HTML loader references the vendored copy first and falls back to the pinned CDN via a dynamic `onerror` loader — **no `document.write`** (deprecated, blocking, CSP-hostile). For complex, regenerable deliverables, separate data and the `option` config into a `config.json` (single canonical format) with a generated `config.js` wrapper (see `.specify/scripts/sync-config.mjs`), so regeneration only edits the config (see Step 4).

### 3. ECharts Best Practices
Use a pinned ECharts 5.x version (e.g. `echarts@5.6.0`). Leverage built-in features: responsive resize, tooltip, legend, toolbox (save as image, data view). Use `dataset` for data management when data is tabular. See [echarts-guide.md](references/echarts-guide.md) for configuration patterns, including graph/state-machine recipes and label-overlap avoidance.

### 4. Rich Interactivity by Default
ECharts provides built-in interactivity (tooltip, legend toggle, zoom, data highlight). Enable these features by default. Add custom interactions only when explicitly requested.

## SDS 实现与强弱落地

**Input contract**：受 draw-diagram 委派时，输入 = SDS（Semantic Drawing Spec）文件路径 —— 逻辑模型 + 几何（canvas、每图元 `box{x,y,w,h}`、zone 盒、relation 锚点）+ weight_plan 档位 + typography 层级；schema owner：[semantic-model.md](../../semantic-model.md)。本技能 **MUST NOT 改写语义**（元素、关系、分区、布局/档位决策）——语法层只拥有：引擎语法、SDS 实现、渲染质量实践、偏离逼近。

### 强弱落地（tier → 绝对值；owner = 本节）

| SDS 档位 | ECharts 绝对值 |
|----------|----------------|
| T1 大模块/分区边界 | zone `graphic` rect `lineWidth: 2.5`；按 `style_intent` 可用虚线 |
| T2 小模块/组件边界 | 节点 `itemStyle.borderWidth: 2.0` |
| T3 数据流 | 边 `lineStyle.width: 1.6` |
| T4 注释 | `lineStyle.width: 1.2` |

关键路径仅色相抬升、线宽封顶 ≤ T2；色相只编码语义、永不编码权重。**复刻覆盖**：`fidelity_intent=reproduction` 的 SDS 携带源图实测线宽，覆盖上表默认值（规则细节见 [sds-realization.md](references/sds-realization.md)）。全图单一线宽/单一边框粗细判不合格。

### 几何落地

`graph` + `layout:'none'` + 4 个隐形 1×1 角锚点节点 + 固定坐标 `*.config.json` 精确兑现 SDS 盒位（SDS box 左上角原点；graph 节点 x/y 为盒中心 → 需换算）。ECharts 是绝对坐标引擎：**预期零偏离**；确实无法兑现的项 MUST 按 Deviation Declaration 规则（semantic-model.md）逼近并量化声明。

映射理据、固定坐标复刻管线（目标像素测量 → config JSON → render.mjs 确定性导出）、bounds-fit 角锚点与边线 lines-series-压节点技巧、渲染质量清单：[references/sds-realization.md](references/sds-realization.md)。

**已知限制与返修判据（引擎事实；某次运行的具体量化值归该次 manifest 与验收记录，不写进本文件当通用门槛）**：

- **节点缩放**：显式 `left/top/width/height` 的固定布局必须配 `zoom: 1` 与 `nodeScaleRatio: 0`，否则默认容器缩放会整体放大四角锚点坐标并裁切组件；坐标恒等按实际回读验收。
- **箭头落点与方向**：原生 graph 的矩形符号不保证精确端口——箭头尖端可能落在目标外接框内或与目标框留有间隙；scatter 箭头的 `symbolRotate` 是渲染期符号约定（owner：[references/sds-realization.md](references/sds-realization.md) §4），不能由声明端点推断方向。落点/方向必须从原生坐标与渲染 SVG 实测（`.specify/scripts/native-readback.py --svg`）；容差与计数由该次验收声明并写入 manifest（`crossings`/`unresolved`），不是跨图通用标准。返修 = 调整端点/走线/旋转/布局后重渲，禁止事后改 PNG。
- **边标签绑定**：标签锚点必须贴附其自身折线，且到任何其他关系折线的距离不得更近——错归 = 硬失败。用 `.specify/scripts/normalize-edge-series.py` 归一化锚点、`native-readback.py` 的 labels 检查复核。
- **SVG 扁平化身份**：导出 SVG 无稳定语义 ID 与分组树，逐边 `to`/parent 不能只靠 SVG 独立重建；须以原生 option + 坐标恒等 + SVG 几何数量/颜色族/顺序交叉核对，身份回溯未完成时 manifest 的 `readback.parents/directions` 记 `partial`。共享同一箭头的多条关系在渲染路径上只能整组核对，报告记 identity note。
- **可读性**：中部跨区曲线与旋转标签在密集图仍拥挤，hover/图例过滤只改善探索，不改善静态总览；不得以交互 pass 代称静态视觉 pass。

四轴验收与 manifest 判据见 [quality-gate.md](../../quality-gate.md)。

## 交互实现（interactivity_intent → ECharts 交互）

语义层在 SDS 中声明**要什么交互**（`interactivity_intent.level` + `forms`；形式分类、档位、默认值与逐 form 验收判据 owner：[semantic-model.md](../../semantic-model.md) § 交互语义与验收，此处不复写）。本节只拥有**怎么实现**。MUST NOT 增删或改判声明的 forms。

**与「Rich Interactivity by Default」的关系**：tooltip / legend toggle / toolbox 保存为图片是本引擎的既有默认，对任何交付保持——`level: none` 不撤默认、也不新增交互义务；`level ≠ none` 时在默认之上把声明的 forms 逐一兑现。既有默认**不足以**充当某个已声明 form 的实现，除非它确实满足该 form 的判据（如声明 `hover` 且 tooltip formatter 输出实质内容即满足；声明 `dashboard` 则不得以「默认已开 tooltip」充数）。

### 形式 → ECharts 配方（引擎语法，本节 owner）

| form | ECharts 实现配方族 |
|------|-------------------|
| `hover` | `tooltip`（formatter 输出实质内容，非空壳）+ `emphasis` 高亮 |
| `click` | `chart.on('click', …)` 选中态/详情；`legendselectchanged` 系列开关 |
| `filter` | legend 开关 / `dataZoom` / 自定义控件 → `setOption` 更新数据集合 |
| `expand-collapse` | `tree` 系列原生 `expandAndCollapse`；固定布局分区用 graphic 分组显隐重绘 |
| `zoom-pan` | `dataZoom`（`inside`/`slider`）在坐标系内缩放平移 |
| `brush` | `brush` 组件 + `brushSelected` 驱动筛选/高亮 |
| `linked-highlight` | 多实例 `echarts.connect(group)` 联动；或事件驱动他图 `dispatchAction` 高亮 |
| `dashboard` | `toolbox`（保存为图片/数据视图/类型切换）+ connect 联动 + 多图共享 design tokens |

### 义务与产物形态

1. **链路闭合**：每个声明 form 必须组件/事件注册 → 状态变化 → `setOption`/`dispatchAction` 生效三环齐全；缺环 = 该 form 未实现（"控件在而无效不算实现"）。
2. **库加载按交付契约 § D7.1 三选一并声明**：既有 pinned 版本 + vendor-first loader（`.specify/scripts/vendor-echarts.sh` 真实落盘、`.specify/scripts/verify-deliverable.mjs` 校验）即「本地 vendor」策略的既定实现；仅在线查看可选 CDN（仍须固定版本）。声明与实际一致性并入 D6 自检。
3. **动画不是交互**：ECharts 默认 `animation` 是输入无关的入场动效，**不得作为任何 form 的达标形态**；判据认的是输入驱动的状态变化。
4. **toolbox「保存为图片」不计为 form 实现**：它是既有默认 + 静态渲染证据通道（与 Step 5 静态快照义务衔接），声明 `dashboard` 时 toolbox 是组合件之一，但单靠它不构成 dashboard 判据。
5. **交付说明**：列出实际具备的交互与触发方式（使用说明不属于交付契约 D4 禁止的图例式解说；其余文字规则 D3–D5 照常适用）。

## Workflow

This skill creates ECharts data visualizations based on user-provided data and requirements. Follow the steps below in order.

**SDS gate**：若输入是 draw-diagram 委派的 SDS 路径，Step 1–2 的语义推导（数据理解、图类/布局选择）已由 SDS 承载——不得重推或改写；直接从 Step 3 开始，按「SDS 实现与强弱落地」+ [references/sds-realization.md](references/sds-realization.md) 兑现。Step 4–5（HTML 组装、验证交付）始终适用。无 SDS 的直接调用按下列步骤全流程执行。

### Step 1: Understand Data & Requirements

Analyze the user's input to determine:

1. **Data structure**: What format is the data in? (Array, table, JSON, CSV, markdown table, etc.)
2. **Data dimensions**: How many variables? Categorical vs quantitative? Time-series?
3. **Visualization goal**: What story should the chart tell? (comparison, trend, distribution, relationship, composition, hierarchy, flow)
4. **Special needs**: Theme preference (light/dark)? Animation? Custom tooltip? Toolbox features?
5. **Multi-chart needs**: Does the user need multiple charts on one page? If so, plan grid layout.
6. **Delivery list**: If the task implies multiple views (e.g. an architecture overview, a state machine, a relationship view, a deployment view), enumerate the **full required view list up front** and keep it for coverage checking at delivery time. Every required view must be either delivered or explicitly waived with a stated reason (see "Coverage Discipline" in Step 2).

Data format handling:
- If data is in a markdown table or plain text table, parse it into ECharts-compatible format
- Prefer `dataset.source` for tabular data with multiple series
- If data has Chinese headers, preserve them for axis labels and legend
- If data volume is large (>50 rows), enable `dataZoom` for scrollable exploration

If critical information is missing, ask **one targeted question**.

### Step 2: Choose Chart Type

Match data characteristics and goals to the appropriate ECharts chart type:

| Goal | Data Type | Recommended Charts (type value) |
|------|-----------|---------------------------------|
| 比较 (Comparison) | Categorical | `bar`, `bar` (horizontal) |
| 趋势 (Trend) | Time-series | `line`, `line` (area) |
| 占比 (Composition) | Part-to-whole | `pie`, `treemap`, `sunburst` |
| 分布 (Distribution) | Quantitative | `scatter`, `boxplot`, `heatmap` |
| 关系 (Relationship) | Two+ quantitative | `scatter`, `graph` |
| 层次 (Hierarchy) | Tree/nested | `tree`, `treemap`, `sunburst` |
| 网络 (Network) | Nodes + Links | `graph`, `sankey` |
| 多维 (Multi-dim) | Multiple attributes | `radar`, `parallel` |
| 指标 (KPI) | Single value | `gauge` |
| 流程 (Funnel) | Stage conversion | `funnel` |
| 金融 (Finance) | OHLC data | `candlestick` |

### Graph / Network & State Machine Views

- **布局选择是语义决策，本节只保留引擎事实。** SDS 在场时，`layout_intent`、zones、每图元盒位由 SDS 承载（谁和谁同区、谁居中、分区等高都是语义层决定），语法层照 [references/sds-realization.md](references/sds-realization.md) 精确兑现，不得在此重新决策；无 SDS 的直接调用才在本层选择。引擎事实：力导向 `graph` 节点自由重叠、无子系统边界与从属语义——是关系视图而非架构图；边界/包含类视图的 ECharts 形态是固定布局（`layout:'none'` + 显式 `x`/`y`，环形拓扑可 `circular`）+ `graphic` rect 分区背景层；仅表达关系时把产物明确标注为「关系视图 / relationship view」，不得冒充架构图。
- **Edge labels occlude in dense graphs.** Do not render all edge labels by default in force layouts with many edges. Default `edgeLabel` to hidden and reveal on hover via `emphasis.edgeLabel: { show: true }`, and/or enable `labelLayout: { hideOverlap: true }` avoidance. Provide a global toggle only when the user explicitly asks for always-on labels.
- **State machines (`graph` with `categories`):** give `[*]` start/end pseudo-nodes a **visible label** (`[*]`, or localized 开始/结束) — never an empty label — and style nodes by state class (steady/transition/exception states) through `categories[].itemStyle` so node fill/border matches the legend and the edge colors.
- **Inferred vs source-described edges (推断边 vs 源描述边):** when the source description does not specify a transition (e.g. "RUNNING 直接 Delete 未详述") and the model completes it, distinguish the inference from described facts visually — recommended: **dashed gray** (`lineStyle: { type: 'dashed', color: '#999' }`) for inferred/completed edges, **solid** colored edges for source-described transitions, **red dashed** for manual-intervention actions (e.g. operator Delete/恢复 on a CRASHED state that only appears in prose, not in the state graph). Add the distinction to the legend or a prominent in-chart footnote (`title.subtext` / `graphic`), not only in a page footer.
- **Correction / arbitration annotation (校正/仲裁标注):** when the model must arbitrate a conflict in the source description (e.g. old vs current architecture, two interpretations of a data path), do not silently correct: (1) present both readings with the chosen one marked and a timestamp where the description contains old and new sections; (2) label partition titles with evolution terms (e.g. "子系统A（已迁移）", "子系统B（演进）") or use a legend split "活跃关系 / 演进关系" instead of a bare "旧" category; (3) cite the correction basis (the source reference/出处) in the delivery notes so the arbitration is reproducible.
- **Explicit omission annotation:** when the model deliberately excludes part of the domain (undefined states, out-of-scope components, unavailable data), annotate the omission on the chart (e.g. `title.subtext`, `graphic` text footnote, or a page note: "PAUSED 态架构未定义故不含") — never omit silently.

### Scope Boundary: When ECharts Is Not the Right Tool

ECharts is a data-viz library, not a diagramming tool. **Deployment diagrams, sequence diagrams, and UML class diagrams** are outside its natural expression — this capability boundary is an ECharts syntax fact; the *routing decision* itself belongs to the draw-diagram front door (routing matrix + exclusivity registry). For such views:
- Recommend the sibling diagram skills (plantuml, mermaid) to the user; or
- If ECharts must render the view anyway, deliver an approximate view (e.g. a `graph` for deployment topology) and **declare the deviation quantitatively** (dimension + magnitude + reason) per the Deviation Declaration rule in [semantic-model.md](../../semantic-model.md), documenting what the view shows and what it cannot show (deployment layers, containment, temporal order).

Never silently substitute one view type for another.

### Coverage Discipline (多视图交付清单)

When the task requires a fixed set of views, keep the delivery list from Step 1 and check it **before delivering**: each required view is either delivered, or explicitly waived with a stated reason (out of scope, substituted by another view with tradeoff noted, or better served by a sibling skill). Do not discover missing views at delivery time.

If multiple chart types are needed, create multiple charts in the same HTML document or use ECharts `toolbox` for type switching.

### Step 3: Build ECharts Option

Based on the chosen chart type and data:

1. **Prepare data**: Format data as `dataset.source` (preferred for tabular data) or inline `series.data`
2. **Configure axes**: Set up `xAxis` and `yAxis` with proper types (`category`, `value`, `time`, `log`)
3. **Define series**: Specify chart type, data mapping (`encode` or direct data), and visual styling
4. **Add components**: title, tooltip, legend, toolbox, dataZoom as needed
5. **Apply styling**: Colors, itemStyle, emphasis effects, animation settings
6. **Shared design tokens**: for multi-chart deliverables (especially with a shared dark theme), define ONE design-token object (palette, theme, background, panel color, fonts, edge-style semantics) and reference it from every chart config — do not scatter hex colors per config (cross-chart consistency, single edit point)
7. **Responsive setup**: Add `window.resize` listener to call `chart.resize()`
8. **Annotate omissions**: If the model deliberately omits part of the domain (undefined states, out-of-scope items), add an explicit annotation (`title.subtext`, `graphic` footnote, or page note) — never omit silently

For ECharts configuration patterns, chart recipes, and component options, reference [echarts-guide.md](references/echarts-guide.md).

### Step 4: Assemble HTML Document

Package everything into a self-contained HTML file using the base template structure:

```html
<!DOCTYPE html>
<html lang="zh">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>[Chart Title]</title>
  <script>
    // ECharts loader: LOCAL ONLY — public CDNs are forbidden (图源不得外发).
    // The local copy MUST exist — run: bash .specify/scripts/vendor-echarts.sh <deliverable-dir>
    // Never use document.write for this loader.
    (function () {
      var s = document.createElement('script');
      s.src = 'vendor/echarts.min.js';
      s.async = false;
      s.onerror = function () {
        var d = document.createElement('div');
        d.setAttribute('data-echarts-missing', '1');
        d.textContent = 'ECharts 本地库缺失：请先运行 vendor-echarts.sh <交付目录>（禁止从公网加载）';
        (document.body || document.documentElement).appendChild(d);
      };
      document.head.appendChild(s);
    })();
  </script>
  <style>
    /* Inline styles */
  </style>
</head>
<body>
  <div id="chart" style="width: 100%; height: 500px;"></div>
  <script>
    // ECharts initialization and configuration
  </script>
</body>
</html>
```

Key requirements:
- ECharts loaded from the **bundled local file** `vendor/echarts.min.js`（5.6.1；源资产 `assets/vendor/echarts-5.6.1.min.js`）——**禁止任何公网 CDN**；keep the version in a code comment. Where practical, add `integrity`/`crossorigin` (SRI) attributes
- **Every deliverable MUST ship a real `vendor/echarts.min.js`** (populated + verified with `.specify/scripts/vendor-echarts.sh <dir>`); the loader loads only that file — no CDN fallback, no `document.write`
- Never reference `vendor/` unless the file actually exists — an empty stub renders a blank canvas and now shows a visible error banner (no network fallback)
- All CSS inline in `<style>` block
- All JavaScript inline in `<script>` block
- Data embedded directly in the script (no external file loading) — **except** complex/regenerable deliverables, where data and the `option` config live in a separate `config.json` (canonical) with a generated `config.js` wrapper so regeneration edits only the config file, not the page scaffold
- Responsive: use `window.addEventListener('resize', () => chart.resize())`
- Use [template.html](assets/template.html) as the starting point

For external-config deliverables:
- Keep ONE canonical format (`*.config.json`); generate the `*.config.js` wrapper with `node .specify/scripts/sync-config.mjs <file>.config.json` — never hand-sync two copies (they drift)
- Before delivery, run `node .specify/scripts/verify-deliverable.mjs <file>.html` for structural checks (vendor presence, loader, config sync, layout)

For multi-chart dashboards:
- Use CSS Grid for layout (e.g., `grid-template-columns: 1fr 1fr`)
- Each chart in its own container `<div>` with unique ID and fixed height
- Initialize separate ECharts instances for each container
- Single resize listener calls `.resize()` on all chart instances
- Add a page title and optional summary section
- **Avoid redundant information**: put shared context (task title, dataset notes, version footnote) in the page-level header/footer once; keep per-chart titles, legends, and footnotes minimal and non-duplicative

For dark theme:
- Use `echarts.init(dom, 'dark')` for built-in dark mode
- Set `body { background: #1a1a2e; }` to match

### Step 5: Save & Verify

1. Save the HTML file to the user's specified path (or suggest a reasonable default like `./output/chart.html`)
2. **Structural verification (program-first, no browser needed)**: run `node .specify/scripts/verify-deliverable.mjs <file>.html` — it checks (a) any referenced `vendor/echarts.min.js` actually exists and is non-empty, (b) the ECharts loader does not use `document.write`, (c) `*.config.js`/`*.config.json` pairs are in sync, (d) fixed-layout graph coordinates have no out-of-bounds nodes or overlaps (canvas size from config `meta.canvasWidth/Height`). Fix all reported problems before delivery
3. **Native + rendered readback (语义与几何)**: run `python3 -B .specify/scripts/native-readback.py --source <file>.config.json --semantics <semantics.json> --svg <rendered.svg> --output <new-report.json>`. Exit codes: 0 = no hard discrepancy, 1 = hard discrepancy, 2 = usage/I/O, 3 = partial evidence. The report lists the actual native records, the semantic diff, measured arrow landing/direction (rendered SVG geometry, not declared endpoints), crossings, edge-through-node hits and label binding. Without an SVG export the arrow geometry is declared-rotation-only and is marked as such — that is not a rendered pass.
4. **Local open verification (渲染证明)**: open the HTML in a browser and confirm the chart actually renders (canvas is not blank, no console errors). For offline-critical deliverables, re-open with network disabled (or `file://` with no CDN access) to prove the vendored copy renders. If a headless browser is available, capture a screenshot, e.g. `chromium --headless --screenshot=out.png --window-size=<w>,<h> <file>.html` — the window height (content height **plus** a margin) and the clipping judgement are owned by the delivery contract's D6「渲染证据几何」row ([../draw-diagram/references/delivery-contract.md](../../delivery-contract.md)); the margin value is not restated here, and a non-blank PNG alone is **not** render evidence
5. **Static snapshot export**: for offline-critical or review-facing deliverables, export a static PNG/SVG of each chart (toolbox "保存为图片", or `chart.getDataURL({ type: 'png', pixelRatio: 2 })`, or the headless screenshot) and deliver it **alongside the HTML** as render evidence — reviewers without a browser or network can verify the actual visual result offline
6. Provide a brief explanation of:
   - What the visualization shows
   - How to interact with it (tooltip, legend toggle, zoom, toolbox)
   - How to modify the data (where in the code to update values)
   - For arbitration/correction cases: the correction basis (source reference/出处) and the timestamped readings, so the interpretation is reproducible

## Output Requirements

- **Delivery contract (read first; rules owned by the front door)**: [../draw-diagram/references/delivery-contract.md](../../delivery-contract.md) — D1/D2 delivery form, D3–D5 user-facing text rules (**in-chart labels and the HTML prose obey the same rules**), D6 pre-delivery self-check. **The rule text and its examples live only in the contract; they are not restated here.** The items below are this engine's **mechanics**; the contract wins on conflict.
- **最短可运行链路**：写 `option/config.json`（`sync-config.mjs` 保 js/json 一致）→ `normalize-edge-series.py --check|--write` 归一化箭头旋转/线端/标签锚点 → `POST` 到共享渲染服务的 echarts 端口换取自包含 HTML → 浏览器实际渲染后用 `getOption`/导出 SVG 回读 → `node .specify/scripts/verify-deliverable.mjs` + `check-layout.mjs` 做结构检查 → `python3 -B .specify/scripts/native-readback.py --source <config> --semantics <semantics> --svg <rendered.svg> --output <new-report>` 做原生 + 渲染回读。服务无图像端点，PNG 由浏览器导出；端口与请求 shape 的 owner 是 [self-deploy-render-service.md](../../self-deploy-render-service.md)，此处不复述。
- Output as a **single `.html` file**（自包含、**零外网依赖**：ECharts 一律走本地 `vendor/echarts.min.js`，never an empty stub）
- **Offline-critical / review-facing deliverables**: `vendor/echarts.min.js` present and non-empty (verified by `.specify/scripts/vendor-echarts.sh` / `.specify/scripts/verify-deliverable.mjs`) AND a static PNG/SVG snapshot of each chart delivered alongside the HTML as render evidence
- ECharts version: **pinned 5.6.1**（bundled `assets/vendor/echarts-5.6.1.min.js`），never a floating `@5` tag
- Canvas-based rendering by default (use SVG renderer only if requested)
- Responsive: works on both desktop and mobile viewports
- Clean, readable code with comments explaining key sections
- Default language: follow user's preferred language for labels and titles
- Built-in interactivity: tooltip, legend toggle enabled by default
- Toolbox: include save-as-image feature by default

## Reference Documents

### Guides (`references/`)

| Document | Content |
|----------|---------|  
| [sds-realization.md](references/sds-realization.md) | SDS 实现（语法层）：SDS box→ECharts 坐标换算、bounds-fit 角锚点、边线 lines-series-压节点、固定坐标复刻管线（测量 → config JSON → render.mjs 确定性导出）、tier 映射理据与复刻覆盖规则、cycle3 渲染质量清单 |
| [echarts-guide.md](references/echarts-guide.md) | ECharts v5 quick reference: option structure, chart types, components, dataset, styling, common chart recipes, plus graph/state-machine/component-view recipes, label-overlap avoidance, and pinned-version/offline fallback patterns |
| [echarts-official-docs.md](references/echarts-official-docs.md) | ECharts official documentation: container sizing, themes, dataset patterns, encode mapping. Load on-demand for deeper understanding |

### Best Practices (`best-practices/`)

**实战沉淀（务必阅读）**：竞技评审与重绘中固化的经验教训，见 [best-practices.md](best-practices/best-practices.md)（最佳实践）与 [pitfalls.md](best-practices/pitfalls.md)（陷阱）——绘制前对照最佳实践，绘制后自查陷阱清单。

### Assets (`assets/`)

| Asset | Purpose |
|-------|---------|  
| [template.html](assets/template.html) | Base HTML template with offline-first ECharts loader (vendored copy + CDN fallback, no `document.write`), responsive setup, and standard initialization pattern |

### Scripts (`.specify/scripts/`)

| Script | Purpose |
|--------|---------|
| [vendor-echarts.sh](.specify/scripts/vendor-echarts.sh) | Download a pinned `echarts.min.js` into the deliverable's `vendor/` and verify it (non-empty, version marker, JS syntax) — makes offline rendering real, not a stub |
| [sync-config.mjs](.specify/scripts/sync-config.mjs) | Generate the `*.config.js` wrapper from the canonical `*.config.json` (or reverse); `--check` mode fails when the pair drifted — no more hand-syncing two copies |
| [check-layout.mjs](.specify/scripts/check-layout.mjs) | Coordinate hygiene for fixed-layout graph configs: out-of-bounds nodes/zones and pairwise node overlaps (canvas size from `meta.canvasWidth/Height`) |
| [verify-deliverable.mjs](.specify/scripts/verify-deliverable.mjs) | Pre-delivery structural checks per HTML: vendor file presence, no `document.write` loader, config js/json sync, layout checks (program-first; the visual check is Step 5) |
| [normalize-edge-series.py](.specify/scripts/normalize-edge-series.py) | Deterministic edge-decoration normalization for the fixed-layout recipe: arrow `symbolRotate` per the measured renderer convention, reversed final micro-segments, label anchors; `--check` / `--write`; refuses overwrite; help/version |
| [native-readback.py](.specify/scripts/native-readback.py) | Shared native readback (`--source/--semantics/[--svg]/--output`): actual records with category-index → zoneId, parents, container endpoints and endpoint identity forms; semantic diff; arrow landing/direction from native coordinates and the rendered SVG; crossings, edge-through-node, label binding; exit codes 0 pass / 1 hard / 2 usage or I/O / 3 partial evidence |

## Quality Checklist

Before delivering the final HTML file, verify:
- [ ] HTML file opens correctly in a browser without errors
- [ ] Browser console shows no JavaScript errors
- [ ] **Local open verification passed**: chart actually renders (canvas non-blank); for offline-critical output, re-opened with network disabled and still renders
- [ ] `.specify/scripts/verify-deliverable.mjs` reports no problems (vendor presence, no `document.write`, config sync, layout)
- [ ] **Offline-critical**: `vendor/echarts.min.js` exists and is non-empty (real file, not an empty stub); static PNG/SVG snapshot of each chart delivered alongside the HTML
- [ ] ECharts CDN link is present and correct (pinned version)
- [ ] No external file dependencies (all data is inline) — or config is external with a single canonical format + generated wrapper (no hand-synced js/json pair)
- [ ] Chart container has proper width and height
- [ ] Tooltip displays correctly on hover
- [ ] Legend is present (for multi-series charts) and toggleable
- [ ] Colors are distinguishable and accessible (avoid red/green only)
- [ ] Data values render correctly (spot-check at least 2 data points)
- [ ] Code has comments explaining data format and key options
- [ ] Title and labels match the user's language preference
- [ ] `window.resize` listener is registered for responsive behavior
- [ ] Toolbox with save-as-image is enabled
- [ ] Multi-chart layout (if applicable) is balanced and aligned
- [ ] Multi-chart deliverables share one design-token object (palette/theme/background), not scattered hex colors
- [ ] ECharts version is pinned (no floating `@5` tag); offline-critical output has a real vendored copy
- [ ] All required views from the delivery list are covered, or explicitly waived with a stated reason
- [ ] Dense graph edge labels are not all visible by default (hover-only or `labelLayout` avoidance)
- [ ] State machine `[*]` pseudo-nodes carry a visible label; node colors match the legend categories
- [ ] Inferred/completed edges (model 补全) are visually distinguished from source-described edges (dashed vs solid); manual-intervention edges are explicit (red dashed) and not only in `desc`/tooltip
- [ ] Fixed-layout graph coordinates are recorded (canvas size/grid rules in config `meta`) and pass the overlap/bounds check
- [ ] Corrections/arbitrations of the source description carry a cited basis (出处) in the delivery notes; old vs new readings are labeled with evolution terms ("已迁移"/"演进") rather than a bare "旧" category
- [ ] Deliberately omitted domain parts (undefined states, out-of-scope items) are annotated explicitly
- [ ] Substituted view types (e.g. a relationship view standing in for a deployment diagram) are documented with their tradeoff
