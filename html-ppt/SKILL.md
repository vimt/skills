---
name: html-ppt
description: 生成"文档型架构幻灯片"——单文件 HTML，浅蓝设计语言，内嵌 mermaid 架构图/时序图/状态图配文字模块。当用户提到"技术设计文档"、"tech design"、"架构 PPT"、"做一份 HTML 幻灯片"、"画架构图配说明"、"把这份 PRD/TD/md 转成幻灯片"、"slide 形式呈现 XX 架构"、"做个可视化的设计文档"时使用。**重点：图（mermaid/SVG）+ 中文文字模块化说明，专为 tech design / 架构总览这类场景设计**，不是普通演讲 PPT、不是 Word、不是 .pptx。即使用户没说"HTML"，只要场景是「用图把架构讲清楚 + 配文字段落」，就用这个 skill。
---

# html-ppt

把技术设计、架构总览、流程时序这类内容生成成 **单文件 HTML 幻灯片**——浅蓝设计语言，多张 slide section，每张 slide 配 mermaid 图或 SVG 画图，搭配文字模块。

## 为什么有这个 skill

写 tech design 时，最难的是把"架构"说清楚。纯文字 markdown 读起来累，PowerPoint 又太 deck 不适合详细文档，正经设计稿 Figma 太重。这套 HTML 模板是中间路线：

- **结构是 PPT**（多张 slide section，每张聚焦 1 个点）
- **内容密度是文档**（每张 slide 可以放图 + 多个文字模块 + 表格 + 代码）
- **图是一等公民**（mermaid + 内嵌 SVG，可 diff 可维护）

输出的 HTML 文件**单文件、可邮件附件、可 Confluence 内嵌、可浏览器直接打开**。

## 何时用 / 何时不用

**用**：
- 写技术设计文档（tech design / TD），需要架构图、时序图、状态机
- 给"架构总览"这种偏宏观的设计做可视化
- 把已有 PRD/TD markdown 转成更易读的格式
- 团队内部分享一个方案，想要比 markdown 更有结构感

**不用**：
- 纯演讲 PPT（用 `marp` / `reveal.js` 风格的 skill）
- 需要导出 .pptx 文件（用 `pptx` skill）
- Word 文档（用 `docx` skill）
- PDF（用 `pdf` skill）
- 内容里**完全没有图**——这套设计语言的灵魂是图，纯文字直接写 markdown 更合适

## 工作流

### Step 1 — 理解输入并列 slide 大纲

不管输入是 markdown 还是用户口头描述的主题，**先和用户对齐 slide 大纲**：

- 总共多少张 slide？经验值 **5-8 张**，超过 10 张说明粒度太细，建议拆成多份 HTML
- 每张 slide 的核心要点是什么（一句话）
- 每张 slide 准备用什么图（决策见下表）

**每张 slide 至少一张图**。如果某张只有文字，要么合并到相邻 slide，要么补一张配图（步骤流 / 网格对比 / mermaid）。这是这个 skill 的底线——没图就不该用它。

#### 用什么画图：mermaid vs 手写 SVG vs PlantUML

**默认 mermaid**，只有"封面级总览图"才升级到手写 SVG。决策表：

| 图的类型 | 推荐 | 理由 |
|---|---|---|
| 简单流程 / 数据流 | **mermaid flowchart** | 自动布局够用，可 diff |
| 时序图 | **mermaid sequenceDiagram** | mermaid 强项 |
| 状态机 | **mermaid stateDiagram** | mermaid 强项 |
| 类图 / 数据模型 | **mermaid classDiagram** | mermaid 强项 |
| 实体关系 | **mermaid erDiagram** | mermaid 强项 |
| 甘特图 / 演进路线 | **mermaid gantt** | mermaid 强项 |
| 部署图 / UML 组件图 | **PlantUML** (`!include`) | PlantUML 强项 |
| **封面级总览架构图** | **手写 SVG** | 见下 |
| **多层嵌套 + 跨层绕路连线** | **手写 SVG** | mermaid 无法表达 |
| **需要颜色 + 虚实编码语义**（红虚线=中断、灰虚线=回流、amber=控制面…） | **手写 SVG** | mermaid 控制粒度不够 |
| **盒子里套盒子 + 紧凑分割线** | **手写 SVG** | mermaid subgraph 呆板 |

**手写 SVG 的代价**：

- 改一个 box 要算坐标，所有依赖坐标的元素跟着改
- 不能像 mermaid 那样 diff（坐标变化 = 整张图变化）
- 心智成本高（需要在脑中维护坐标系）

**实战建议**：一份 HTML 里**最多 1-2 张**手写 SVG（一般就是 Slide 1 的总览图），其余全部 mermaid。**不要全部用 SVG**——维护成本会爆炸。

SVG 模板和坐标速查见 `references/svg-recipes.md`。

### Step 2 — 起稿骨架

读 `assets/skeleton.html`，把 `{{TITLE}}` / `{{KICKER}}` / `{{SUBTITLE}}` / `{{DATE}}` 替换好。然后在 `{{SLIDES}}` 位置开始填 `<section>`。

骨架的 CSS 已经把所有 token 和组件样式定义好，**不要改 CSS**（除非用户主动要求换色）。你的工作是写 `<body>` 里的内容。

骨架自带 **右上角悬浮导航**：JS 启动时自动扫描 `main > section`，给没有 id 的加 `id="slide-N"`，并按 `.slide-title` 的文本（按 `—` / `·` 切第一段）生成 nav 项。**作者无需写 nav、不用手动维护**。如果默认提取的短标题不合适（标题里没有分隔符、或想换个名字），在 section 上加 `data-nav-title="自定义短标题"` 覆盖即可。

### Step 3 — 逐张 slide 填内容

每张 slide 的标准结构：

```html
<section>
  <div class="slide-label">Slide N</div>
  <h2 class="slide-title">标题</h2>
  <p class="slide-desc">一句话说明这张 slide 讲什么</p>

  <!-- 主体：图 + 文字模块 -->

</section>

<hr class="sep" />
```

主体内容**按需组合**这些组件（详见 `references/components.md`）：
- `layer` + `node` + `cmd-pill`：分层架构条带
- `diagram > mermaid`：mermaid 图（最常用，配方见 `references/mermaid-recipes.md`）
- `grid-2` / `grid-3` + `box`：左右对比 / 三栏并列
- `step-flow`：编号步骤流
- `table`：数据表
- `pre/code`：代码片段
- `note`：slide 收尾的"核心洞察"
- `summary-grid`：最后一张的"X 个原则"总结

**不要发明新组件**——这套 token 已经把视觉一致性兜住，自创会让整体感崩。

### Step 4 — 在浏览器验证

写完打开浏览器看一眼。三件事必查：

1. **mermaid 是否成功渲染**——源码错了会渲染失败显示原文，肉眼立刻发现
2. **是否有横向滚动**——layer / 长 mermaid 图可能撑破容器，但通常可以接受
3. **配色是否过载**——一张 slide 里超过 2 种 box 颜色 + 多种 note 类型，就是太花了

启动方式：直接 `open <file>.html`，或用项目里现成的 server（如 invest workspace 的 `clawask` skill 暴露端口）。

### Step 5 — 迭代修改：写 Python 脚本，按行替换

**Edit 工具改这种文件几乎一定踩坑**——中文 + 全角标点 + 多行 SVG，`old_string` 必须逐字节精确，**ASCII `:` 和全角 `：` 看上去一样但匹配失败**。3 处以上改动就该写 Python 脚本。

**推荐写法：按行号替换，不写 old_string**。Read 文件拿到 line range，脚本里直接按 `[start, end]` 整段重写——没有字符匹配环节，没有标点踩坑机会。

```python
path = "/abs/path/to/slides.html"
with open(path, "r", encoding="utf-8") as f:
    lines = f.read().splitlines(keepends=True)

def replace_lines(start, end, new_block, label, expect_contains=None):
    """1-indexed, inclusive。new_block='' 用来删除。"""
    global lines
    if expect_contains:
        snippet = "".join(lines[start-1:end])
        assert expect_contains in snippet, f"[FAIL] {label}: 行号取错了?"
    new_lines = new_block.splitlines(keepends=True) if new_block else []
    if new_lines and not new_lines[-1].endswith("\n"):
        new_lines[-1] += "\n"
    lines[start-1:end] = new_lines
    print(f"[ok] {label} (lines {start}-{end})")

# ════ 多个改动必须从大行号往小做,上面的 range 才不会被推走 ════
replace_lines(1052, 1071, "", "删 Slide 5 末尾差异表")
replace_lines(866, 1047, open("/tmp/new_svg.svg").read(), "主 SVG 重画",
              expect_contains="DWM · Digital Worker Management")

with open(path, "w", encoding="utf-8") as f:
    f.writelines(lines)
```

为什么比 old_string 替换好：

- **没有 old_string** → 无字符匹配，全角标点零踩坑
- **行号直接从 Read 复制** → 不用手抄
- **`expect_contains` 做轻量校验** → 行号错了立刻 assert fail，不会静默改错位置
- **大段 SVG 重写**：`new_block` 可从外部文件 `open(...).read()`，不用塞进 Python 三引号

**唯一纪律**：多个改动**从大行号往小行号做**，否则上面的 range 会因为下面的改动而失效。

什么时候**还是用 Edit**：

- 改一句话、一个数字、一个 class —— Edit 一行命令搞定
- 全文唯一短串重命名 —— `Edit(replace_all=true)` 一把过

详细脚本模板、术语全局替换、行号偏移调试、长 `new_block` 管理见 `references/python-patching.md`。

### Step 6 — 并行编辑：用 `assets/slides_cli.py` 拆并 deck

5-10 张 slide 一起改，如果想 **多个 subagent 并行改不同 slide**，或 **大改某张 SVG 时单独在浏览器调试**，先把 deck 拆开：

```bash
# 拆:产生 deck-split/slide-01.html ... slide-NN.html(每张独立可渲染)
python3 .claude/skills/html-ppt/assets/slides_cli.py split deck.html

# 并行编辑各 slide-NN.html(可分发给不同 subagent)
# ...

# 合回原 deck
python3 .claude/skills/html-ppt/assets/slides_cli.py merge deck-split/
```

每个 `slide-NN.html` 是**完整的独立 HTML**——head/style/mermaid script 齐全，浏览器直接打开就渲染。

约束：**split-edit-merge 期间不要新增 / 删除 slide**（template 的 marker 数量是固定的）。如果需要增减 slide，先 merge 回去、改完后再 split。

往返一致性已用真实 deck round-trip 验证（split → merge 后 diff = 0）。

## 设计原则（写 slide 时记住）

1. **图是主角，文字是配角。** 每张 slide 视觉中心是图，文字模块在图周围补充语境。不要写"先一大段文字然后底下塞个图"——把图提到前面或者放在 grid 一列。

2. **一张 slide 一个点。** 不要把"架构 + 时序 + 数据模型"挤在一张里。宁可拆成 3 张也不要做"百科全书 slide"。

3. **颜色对应语义，不对应"好看"。** `blue` 主线、`green` OK、`amber` 注意、`red` 错误。同时用 3 种以上 box 颜色基本都是错的。

4. **slide-desc 要有，但短。** 一两句话告诉读者"这张讲什么"。读者扫这一行决定要不要细看下面的图。

5. **note 是收尾。** 放在 slide 末尾作"核心洞察 / 关键提醒 / 为什么这么设计"，一张 slide 最多一个 note。

6. **代码不要喧宾夺主。** 深色 `<pre>` 块视觉重量很大。一张 slide 一个 `<pre>` 上限；多了拆到代码附录页或者外部 gist。

## 输出位置

默认输出到当前工作目录，文件名 `<topic-slug>.html`（中文主题转拼音或英文 slug）。如果用户指定了路径就放指定路径。

## 详细参考（按需读）

- **`references/design-tokens.md`** — CSS variables 全集 + 配色语义 + 字号梯度 + mermaid 主题
- **`references/components.md`** — 所有组件的 HTML 片段 + 何时用 + 渲染要点
- **`references/mermaid-recipes.md`** — flowchart / sequence / class / ER / state / gantt 的可复用样例 + 节点形状速查
- **`references/svg-recipes.md`** — 手写 SVG 的坐标布局 / 箭头 marker / 配色 token / 常用绕路写法（封面级总览图用）
- **`references/python-patching.md`** — 用 Python 脚本批量改 HTML 的套路（比 Edit 稳，专治中文 / 全角标点 / 大段 SVG 重写）
- **`assets/skeleton.html`** — 最小可用骨架（CSS + hero + mermaid init，主体留空）
- **`assets/example.html`** — 完整 5 张 slide 示例（事件驱动订单服务），覆盖所有主要组件
- **`assets/slides_cli.py`** — split / merge 工具，把 deck 拆成单 slide HTML 并行编辑，再合回去

> 起稿时建议同时打开 `skeleton.html`（拷骨架）和 `example.html`（看组合套路），两边参考着写。
