# 组件库

所有可复用的 HTML 片段。每个组件给：**何时用 → HTML 代码 → 渲染要点**。

按需复制即可，**不要重新发明组件**——这套 token 已经把视觉一致性兜住，自创组件会破坏整体感。

## 目录

1. [Hero（标题区）](#hero)
2. [Slide section（基本幻灯片骨架）](#slide-section)
3. [Layer + Node（横向架构条带）](#layer--node)
4. [Box（信息卡）](#box)
5. [Note（强调说明）](#note)
6. [Grid 2/3（左右 / 三栏布局）](#grid)
7. [Step flow（编号步骤）](#step-flow)
8. [Summary grid（总结网格）](#summary-grid)
9. [Table（表格）](#table)
10. [Code 块](#code)
11. [Diagram + Mermaid 容器](#diagram)

---

## Hero

**何时用**：每份 HTML 顶部一个，整篇只能有一个。

```html
<header class="hero">
  <div class="kicker">DIGITAL WORKER OVERALL ARCHITECTURE</div>
  <h1>Digital Worker 整体架构</h1>
  <p class="subtitle">
    Coding Agent × Test Agent 上下文协作方案 —— 由 Monee DW Workflow Portal 编排
  </p>
  <div class="meta">
    <span class="pill">版本：v1</span>
    <span class="pill">更新日期：2026-05-20</span>
    <span class="pill">作者：xxx</span>
  </div>
</header>
```

**要点**：
- `kicker` 全英文大写 + tracking 字距，作"上眼标签"
- 副标题最多 2 行，太长就拆到第一张 slide 里
- meta pills 控制在 2-4 个，多了乱

## Slide section

**何时用**：一张幻灯片 = 一个 `<section>`。相邻 section 用 `<hr class="sep" />` 分隔。

```html
<section>
  <div class="slide-label">Slide 3</div>
  <h2 class="slide-title">Agent 架构</h2>
  <p class="slide-desc">
    一句到两句话点题，给读者预期。
  </p>

  <!-- 主体内容：图 / box / table / step-flow / layer 等任意组合 -->

</section>

<hr class="sep" />
```

**要点**：
- `slide-label` 用 `Slide N`、`第 N 节`、章节简写都行；它的作用是建立"PPT 翻页感"
- `slide-title` 自带左侧蓝色色条，不需要额外修饰
- `slide-desc` 可省，但**有它整体节奏更稳**
- **每张 slide 至少包含 1 张图（mermaid/SVG/layer），否则用纯文字 doc 更合适**
- 右上角悬浮导航 JS 自动扫描 section 并按 `slide-title` 切第一段作为 nav 项；嫌默认提取不准，给 section 加 `data-nav-title="短标题"` 覆盖（如 `<section data-nav-title="DWM 设计">`）。无需手写 nav HTML。

## Layer + Node

**何时用**：画"分层架构"——多层组件横向铺开，层与层之间用箭头分隔。这是这套设计语言**最有辨识度**的组件。

```html
<div class="layer">
  <div class="layer-header">
    <div class="layer-title">需求输入</div>
    <div class="layer-desc">PM 通过自然语言描述需求</div>
  </div>
  <div class="layer-body">
    <div class="node-group">
      <div class="node emphasized">PM</div>
      <div class="node-children">
        <div class="cmd-pill">自然语言需求</div>
      </div>
    </div>
    <div class="node-group">
      <div class="node">Chat Interface</div>
      <div class="node-children">
        <div class="cmd-pill">多轮对话</div>
        <div class="cmd-pill">需求澄清</div>
      </div>
    </div>
  </div>
</div>

<!-- 层与层之间用蓝色↓箭头 -->
<div class="layer-divider"><div class="shaft"></div><div class="head"></div></div>

<div class="layer emphasized">
  <!-- emphasized 给这层加重点底色 -->
  ...
</div>
```

**要点**：
- 一张 slide 内 layer 数量控制在 **2-5** 之间，超过 5 层视觉就太重了
- 每层用 `emphasized` 突出 1 层即可（强调位）
- node 也有 `emphasized` 变体（蓝色边框加粗）
- 节点下面挂 `cmd-pill` 列具体技术 / 命令，2-4 个最合适
- 列表形态用 `<div class="node with-list">`（见下）

### node 的列表变体

**何时用**：节点需要附带一组并列子项（比如「Knowledge Base / L1-Overview / L2-Domain / L3-Implementation」）。

```html
<div class="node with-list">
  <div class="node-title">Knowledge Base</div>
  <div class="node-list">
    L1-Overview<br/>
    L2-Domain<br/>
    L3-Implementation
  </div>
</div>
```

## Box

**何时用**：把一段信息圈起来强调；多个并列时配合 `grid-2`/`grid-3`。

```html
<div class="box">
  <div class="box-title">默认 Box</div>
  <p>普通信息</p>
</div>

<div class="box blue">
  <div class="box-title">蓝色 Box</div>
  <p>主题信息 / 当前重点</p>
</div>

<div class="box green">
  <div class="box-title">绿色 Box</div>
  <p>OK / 优势 / 通过</p>
</div>

<div class="box amber">
  <div class="box-title">橙色 Box</div>
  <p>注意 / 限制 / 踩坑</p>
</div>

<div class="box purple">
  <div class="box-title">紫色 Box</div>
  <p>辅助强调（少用）</p>
</div>
```

**要点**：用色对应**语义**，不是好看就用。如果 3 个 box 并列且没有语义区分，全部默认色就行。

## Note

**何时用**：整张 slide 末尾的"核心洞察"、"关键提醒"、"为什么这么设计"。带左侧色条。

```html
<div class="note">
  <b>核心洞察：</b>正文……
</div>

<div class="note warn">
  <b>注意：</b>限制 / 风险
</div>

<div class="note ok">
  <b>已验证：</b>方案的优势 / 已经做过的事
</div>
```

**要点**：
- 一张 slide 最多 1 个 note，**滥用会失去强调价值**
- 通常放在 slide 末尾作"收口"，不要插在中间
- 关键字用 `<b>` 加粗，note 内不要再嵌套 box

## Grid

**何时用**：左右对比 / 三栏并列。

```html
<!-- 两栏 -->
<div class="grid-2">
  <div class="box">左</div>
  <div class="box">右</div>
</div>

<!-- 三栏 -->
<div class="grid-3">
  <div class="box">栏 1</div>
  <div class="box">栏 2</div>
  <div class="box">栏 3</div>
</div>
```

grid 内容**不一定是 box**——也可以是任意元素，比如左边是文字段落、右边是 mermaid 图。

## Step flow

**何时用**：纵向编号步骤流（1→2→3）。每步带蓝色圆形数字 + 短文字。

```html
<div class="step-flow">
  <div class="step-item">
    <div class="step-num filled">1</div>
    <div class="step-text"><b>PM 发起需求</b> —— 描述具体动作</div>
  </div>
  <div class="step-connector"></div>

  <div class="step-item">
    <div class="step-num filled">2</div>
    <div class="step-text"><b>需求澄清</b> —— ……</div>
  </div>
  <div class="step-connector"></div>

  <div class="step-item">
    <div class="step-num">3</div>   <!-- 不填充：表示未完成 / 后续步骤 -->
    <div class="step-text">……</div>
  </div>
</div>
```

**要点**：
- `step-num.filled` 是蓝底白字（已完成 / 重点步骤）；不带 `.filled` 是白底蓝字
- 适合 5-10 步的中等长度流程；超过 10 步用 mermaid flowchart
- 配合 `grid-2` 可以做"Phase 1 / Phase 2"双栏步骤

## Summary grid

**何时用**：最后一张 slide 的"X 个核心要点"总结。

```html
<div class="summary-grid">
  <div class="summary-item">
    <div class="num">01</div>
    <div class="label"><b>文本化 Workspace</b><br/>所有过程产物都是文本，Agent 可读</div>
  </div>
  <div class="summary-item">
    <div class="num">02</div>
    <div class="label"><b>对等 Agent 模式</b><br/>两个 Agent 独立演进</div>
  </div>
  <!-- ... 通常 6 项凑成 3×2 -->
</div>
```

**要点**：3×2 (6 项) 是黄金数量。3、4 项可以用 grid-3 + summary-item 平铺；超过 6 项就分两个 grid。

## Table

**何时用**：标准的对比 / 属性表。

```html
<table>
  <thead>
    <tr>
      <th>维度</th>
      <th>方案 A</th>
      <th>方案 B</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>解耦度</b></td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr class="hl">
      <td><b>性能</b></td>
      <td>...</td>
      <td>...</td>
    </tr>
  </tbody>
</table>
```

**要点**：
- `tr.hl` 让该行用浅米色背景突出（适合"重点维度"）
- 表头自带浅蓝底
- 列数 ≤ 5；列多了换成多张 table 或 grid-2

## Code

**何时用**：贴一段代码 / 命令 / 配置。深色背景模仿 IDE。

```html
<p>Agent 通过标准文件操作渐进式获取信息：</p>
<pre><code>grep -r "关键词" jira/JIRA-123/
cat jira/JIRA-123/prd.md
find knowledge/ -name "*.md"</code></pre>
```

**Inline code**：用 `<code>tech-design.md</code>` 标记文件名 / 字段名 / 命令片段。

**要点**：
- `<pre>` 最大高度 460px，超出自动滚动
- 不引入 highlight.js / prism 等高亮库——保持纯净（如果你确实需要语法高亮，再单独加）

## Diagram

**何时用**：放 mermaid 图或内嵌 SVG。给图一个统一的"白纸样"容器。

```html
<div class="diagram">
  <div class="mermaid">
flowchart LR
    A[节点 A] --> B[节点 B]
    B --> C[节点 C]
  </div>
</div>
```

或者直接放 SVG：

```html
<div class="diagram">
  <svg viewBox="0 0 1200 600" style="width:100%; height:auto; display:block;" xmlns="http://www.w3.org/2000/svg">
    <!-- 自己画的 SVG -->
  </svg>
</div>
```

**要点**：
- mermaid 图首选——更易维护、复用 token 主题
- 复杂的"分层箭头 + 多向连接"（参考 `0.overall.html` slide 3）才考虑手写 SVG
- mermaid 配方见 `mermaid-recipes.md`
