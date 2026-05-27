# 手写 SVG 配方

封面级总览架构图用手写 SVG。mermaid 适合可 diff 的常规图（流程、时序、状态机），但碰到"多层嵌套 + 跨层绕路 + 颜色编码语义"就不够用 —— 那就来这里。

> **使用门槛**：手写 SVG 要在脑中维护坐标系。值得为 doc 的 1-2 张封面图投入；不要把所有图都手画。

参考实现：

- `0.overall.html` slide 3（Agent 架构总图，7 层嵌套 + 中断/返回两条外侧虚线）
- `1.0Architecture.html` slide 1（数字员工总图，5 层 + Redis Stream 内部 5 个颜色编码 channel + 双向 + 双外侧虚线）

---

## 1. 容器骨架

放在 `.diagram` 容器里，宽度 100%、高度自适应：

```html
<div class="diagram">
  <svg viewBox="0 0 1200 760"
       style="width:100%; height:auto; display:block; min-width:1000px;"
       xmlns="http://www.w3.org/2000/svg">
    <defs><!-- 箭头 marker --></defs>
    <!-- 内容 -->
  </svg>
</div>
```

**viewBox 选择**：

| 内容规模 | 推荐 viewBox |
|---|---|
| 3-4 层简单架构 | `0 0 1200 560` |
| 5 层标准架构 | `0 0 1200 760` |
| 7+ 层复杂架构 | `0 0 1200 900` |

**min-width**：建议 `1000px` 起步，让手机/窄屏触发横向滚动而不是缩成不可读。

## 2. 箭头 marker（必备）

写在 `<defs>` 里，整张图复用：

```html
<defs>
  <!-- 主流（深色 实线） -->
  <marker id="ah-dark" markerWidth="7" markerHeight="6" refX="6.5" refY="3" orient="auto">
    <polygon points="0 0, 7 3, 0 6" fill="#475467"/>
  </marker>
  <!-- 主流反向（用于双向箭头的 marker-start） -->
  <marker id="ah-dark-rev" markerWidth="7" markerHeight="6" refX="0.5" refY="3" orient="auto">
    <polygon points="7 0, 0 3, 7 6" fill="#475467"/>
  </marker>
  <!-- 事件回流 / 异步回写（灰色 虚线） -->
  <marker id="ah-gray" markerWidth="7" markerHeight="6" refX="6.5" refY="3" orient="auto">
    <polygon points="0 0, 7 3, 0 6" fill="#94a3b8"/>
  </marker>
  <!-- 控制面 / 注意（amber 虚线） -->
  <marker id="ah-amber" markerWidth="7" markerHeight="6" refX="6.5" refY="3" orient="auto">
    <polygon points="0 0, 7 3, 0 6" fill="#b7791f"/>
  </marker>
  <!-- 中断 / 异常（红色 虚线） -->
  <marker id="ah-red" markerWidth="7" markerHeight="6" refX="6.5" refY="3" orient="auto">
    <polygon points="0 0, 7 3, 0 6" fill="#c2413a"/>
  </marker>
</defs>
```

`refX` / `refY` 是箭头尖端的锚点。`refX=6.5` 让箭头尖正好落在线段终点，不会被矩形吃掉。

## 3. 颜色 / 字号 token

跟 design-tokens 对齐，**不要发明颜色**：

| 用途 | fill | stroke |
|---|---|---|
| 默认容器 | `#fff` | `#d7dde8` |
| 默认软底 | `#fbfcff` | `#e8edf5` |
| 强调（主线 / 当前重点） | `#eaf1ff` | `#2563eb` |
| 数据库 / 存储 | `#fff8d8` | `#b7791f` |
| OK / 成功 / 通过 | `#e8f7ef` | `#bce7d1` |
| 警告 / 注意 | `#fff4df` | `#f2d79e` |
| 错误 / 中断 | `#fff0ee` | `#ffb4ac` |
| 中性灰 | `#f5f5f0` | `#d7dde8` |
| Human / 用户 | `#f1f5fb` | `#475467` |

**字号梯度**（保持图内字号一致，否则很乱）：

| 用途 | font-size | font-weight |
|---|---|---|
| 大节点标题（顶级容器） | 14 | 700 |
| 节点标题 | 13 | 700 |
| 节点副标题 | 11-12 | 600 |
| 内部小盒子标题 | 10-11 | 600 |
| 描述 / 副说明 | 9-10 | 400, fill `#667085` |
| 边标签 / 行动 | 9-10 | 600 |
| 图例文字 | 10-11 | 400 |

## 4. 五层架构图骨架（最常用）

参考 `1.0Architecture.html` Slide 1。viewBox `0 0 1200 760`：

```
┌───────────────────────────────────────────────────────────┐
│  Layer 1  Human               y=20-64    (h=44)           │
├───────────────────────────────────────────────────────────┤
│  Layer 2  Portal / 编排       y=100-220  (h=120)          │
├───────────────────────────────────────────────────────────┤
│  Layer 3  Bus / 消息总线      y=260-360  (h=100)          │
├───────────────────────────────────────────────────────────┤
│  Layer 4  Workers / 执行体    y=400-580  (h=180)          │
├───────────────────────────────────────────────────────────┤
│  Layer 5  Workspace / 产物    y=620-680  (h=60)           │
├───────────────────────────────────────────────────────────┤
│  Legend                       y=700-744  (h=44)           │
└───────────────────────────────────────────────────────────┘
```

**层间距**统一 40px（如 `64 → 100`、`220 → 260`），视觉节奏一致。
**水平边距** 80px（`x=80, w=1040`），左右各留 80 给绕路虚线。

## 5. 节点形状速查

```html
<!-- 普通矩形 -->
<rect x="100" y="100" width="200" height="60" rx="8"
      fill="#fff" stroke="#d7dde8" stroke-width="1.5"/>

<!-- 强调矩形（主线 / 当前重点） -->
<rect x="100" y="100" width="200" height="60" rx="8"
      fill="#eaf1ff" stroke="#2563eb" stroke-width="2"/>

<!-- Dashed 外框（容器 / Deployment 边界） -->
<rect x="80" y="100" width="1040" height="120" rx="12"
      fill="none" stroke="#9bbcff" stroke-width="1.5" stroke-dasharray="6,3"/>

<!-- 圆柱（数据库 / Git 仓库 / 存储） -->
<!-- 简化版：圆角矩形 rx >= height/2 -->
<rect x="400" y="620" width="400" height="60" rx="30"
      fill="#fff8d8" stroke="#b7791f" stroke-width="1.5"/>

<!-- 圆柱完整版（带顶部椭圆暗示 3D） -->
<ellipse cx="600" cy="620" rx="200" ry="10"
         fill="#fff8d8" stroke="#b7791f" stroke-width="1.5"/>
<rect x="400" y="620" width="400" height="50"
      fill="#fff8d8" stroke="#b7791f" stroke-width="1.5"/>
<ellipse cx="600" cy="670" rx="200" ry="10"
         fill="#fff8d8" stroke="#b7791f" stroke-width="1.5"/>
```

## 6. 文本居中（最容易出错）

```html
<!-- ✅ 居中：text-anchor + 算中点 -->
<rect x="100" y="100" width="200" height="60"/>
<text x="200" y="135"           <!-- x = 100 + 200/2 = 200 -->
      text-anchor="middle"
      font-size="13" font-weight="700" fill="#1f2937">标题</text>

<!-- 多行：每行 +14px 到 +18px -->
<text x="200" y="130" text-anchor="middle" font-size="13" font-weight="700">标题</text>
<text x="200" y="148" text-anchor="middle" font-size="10" fill="#667085">副说明</text>
```

**y 是 baseline，不是顶部**。一个 13px 的字母 y=130 等于字的中线在 ~125。要垂直居中一行字，y 设为 rect 中心 + 4 左右。

## 7. 连线 —— 直线 / polyline / 绕路

```html
<!-- 直线 + 单向箭头 -->
<line x1="485" y1="64" x2="485" y2="100"
      stroke="#475467" stroke-width="1.5"
      marker-end="url(#ah-dark)"/>

<!-- 双向箭头 -->
<line x1="260" y1="570" x2="500" y2="620"
      stroke="#475467" stroke-width="1.5"
      marker-start="url(#ah-dark-rev)"
      marker-end="url(#ah-dark)"/>

<!-- polyline 拐角（标准 ⌐ 形）-->
<polyline points="820,210 820,240 490,240 490,260"
          fill="none" stroke="#475467" stroke-width="1.5"
          marker-end="url(#ah-dark)"/>

<!-- 外侧绕路虚线（这是 SVG 比 mermaid 强的核心） -->
<!-- 例：Workers 右下 → 绕过 etcd 右侧 → 回到 etcd 右侧入口 -->
<polyline points="1120,470 1160,470 1160,310 1120,310"
          fill="none" stroke="#b7791f" stroke-width="1.2"
          stroke-dasharray="5,3"
          marker-end="url(#ah-amber)"/>

<!-- 边标签（旋转 90°，沿绕路虚线） -->
<text x="1167" y="390"
      font-size="9" fill="#b7791f"
      transform="rotate(-90,1167,390)">lease 30s</text>
```

**绕路 polyline 套路**：

| 绕路方向 | points 写法 |
|---|---|
| 左外侧绕（下层 → 上层） | `起点,y起 → x左外,y起 → x左外,y终 → 终点,y终` |
| 右外侧绕（同上反向） | `起点,y起 → x右外,y起 → x右外,y终 → 终点,y终` |
| 上下两段拼接 | `起,y起 → 起,y中 → 终x,y中 → 终x,y终` |

**线条样式语义**（图例里要解释）：

| 样式 | 颜色 | 用途 |
|---|---|---|
| 实线 1.5px | `#475467` 深灰 | 主流 / 同步调用 / 强连接 |
| 虚线 `5,3` 1.2px | `#94a3b8` 浅灰 | 异步 / 事件 / 回写 |
| 虚线 `5,3` 1.2px | `#b7791f` amber | 控制面 / lease / Watch |
| 虚线 `4,2` 1.2px | `#c2413a` 红 | 中断 / 异常 / 抢占 |

## 8. Legend（图例）

每张复杂 SVG 末尾都要有图例，告诉读者颜色和虚实代表什么：

```html
<rect x="100" y="700" width="1000" height="44" rx="6"
      fill="#fbfcff" stroke="#e8edf5" stroke-width="1"/>

<!-- 线条样式图例 -->
<line x1="120" y1="722" x2="158" y2="722" stroke="#475467" stroke-width="1.5"
      marker-end="url(#ah-dark)"/>
<text x="166" y="726" font-size="11" fill="#475467">主任务流</text>

<line x1="290" y1="722" x2="328" y2="722" stroke="#94a3b8" stroke-width="1.2"
      stroke-dasharray="5,3" marker-end="url(#ah-gray)"/>
<text x="336" y="726" font-size="11" fill="#94a3b8">事件回流</text>

<!-- 色块图例 -->
<rect x="500" y="715" width="20" height="14" rx="3"
      fill="#eaf1ff" stroke="#9bbcff"/>
<text x="526" y="726" font-size="11" fill="#1f2937">normal</text>
```

## 9. 嵌套套盒子（mermaid 做不到的）

外层 dashed 容器 + 里面紧凑排列的小盒子：

```html
<!-- 外层 Deployment 边界（虚线） -->
<rect x="80" y="400" width="1040" height="180" rx="12"
      fill="none" stroke="#bce7d1" stroke-width="1.5" stroke-dasharray="6,3"/>
<text x="100" y="420" font-size="11" font-weight="700" fill="#0f8a5f">
  DigitalWorker Deployment
</text>

<!-- Pod 1（容器内的中盒子） -->
<rect x="110" y="435" width="300" height="135" rx="8"
      fill="#fbfcff" stroke="#bce7d1" stroke-width="1.5"/>
<text x="260" y="455" text-anchor="middle" font-size="12" font-weight="700">
  clawagent-invest
</text>

<!-- Pod 内部的 3 个小组件 -->
<rect x="125" y="485" width="90" height="70" rx="4"
      fill="#fff" stroke="#d7dde8" stroke-width="1"/>
<text x="170" y="503" text-anchor="middle" font-size="10" font-weight="600">ccagent</text>
<!-- ... 重复 2 次 -->
```

**间距经验值**：

- 外层容器内边距 `30px`（label 距离顶部）
- 中盒子之间 gap `30-40px`
- 小盒子之间 gap `10-15px`

## 10. 手写 SVG 甘特图（替代 mermaid gantt）

mermaid gantt 在窄容器里渲染问题严重（bar 挤压、月份标签重叠）。task ≥ 6 或跨度 ≥ 6 月时直接走 SVG。

**布局公式**：

```
viewBox: 0 0 1200 (60 + tasks_count × 24 + 100)
X 轴范围: x=180 ~ x=1140 (chart area = 960 px)
每天 px: 960 / total_days
每个 task bar: height=20, gap=4
section 横向通栏背景色块: 让阶段一眼可见
```

**关键技巧**：

1. **task 标签放 bar 右侧**（不放 bar 内）。mermaid 默认把标签塞 bar 内，bar 短时看不清。
2. **垂直网格虚线贯穿整张图**：`<line x1="X" y1="76" x2="X" y2="bottom" stroke="#e8edf5" stroke-dasharray="2,3"/>`，任何 bar 在哪个月一目了然。
3. **红色"今天"线**：起点用 `stroke="#c2413a" stroke-dasharray="3,2"` 标注，是个视觉锚点。
4. **底部里程碑三角**：`<polygon points="X,Y X+8,Y+8 X,Y+10 X-8,Y+8" fill="..."/>` 标关键时间点。
5. **Phase 横向通栏色块**：用 box 颜色编码（blue/green/amber 各代表一个 phase），任务 bar 用同色系填充。

**最小可复用模板**：

```html
<svg viewBox="0 0 1200 470">
  <!-- 标题 -->
  <text x="600" y="28" text-anchor="middle" font-size="14" font-weight="700">演进路线 · 2026.05–2027.01</text>

  <!-- X 轴 + 月份刻度 -->
  <line x1="180" y1="70" x2="1140" y2="70" stroke="#475467" stroke-width="1.5"/>
  <!-- 重复：刻度线 + 月份标签 -->
  <line x1="224" y1="68" x2="224" y2="76" stroke="#475467"/>
  <text x="224" y="60" text-anchor="middle" font-size="10" fill="#475467">06</text>
  <!-- ... -->

  <!-- 垂直网格虚线 -->
  <g stroke="#e8edf5" stroke-dasharray="2,3">
    <line x1="224" y1="76" x2="224" y2="450"/>
    <!-- ... 每个月份刻度处一条 -->
  </g>

  <!-- "今天"红线 -->
  <line x1="180" y1="76" x2="180" y2="450" stroke="#c2413a" stroke-dasharray="3,2"/>

  <!-- Phase 横向通栏 -->
  <rect x="20" y="100" width="1160" height="88" rx="6" fill="#f5f8ff" stroke="#c8d9ff"/>
  <text x="32" y="118" font-size="11" font-weight="700" fill="#2563eb">Phase 1 基础建设</text>

  <!-- task bar -->
  <rect x="180" y="142" width="120" height="20" rx="3" fill="#9bbcff" stroke="#2563eb"/>
  <text x="306" y="156" font-size="10" fill="#1f2937">task 名 (30d)</text>

  <!-- 里程碑三角 -->
  <polygon points="480,455 488,463 480,465 472,463" fill="#2563eb"/>
  <text x="480" y="448" text-anchor="middle" font-size="9" fill="#2563eb">M1 描述</text>
</svg>
```

完整实例见 `1.0Architecture.html` Slide 8。

## 11. 调试技巧

写 SVG 时眼睛容易看不出来错位，几个常用调试招：

1. **临时给所有 rect 加 `fill-opacity="0.3"`**：能看清各盒子的占位区域有没有重叠
2. **临时用 `<rect>` 红色描边整张 viewBox**：确认 viewBox 大小是否足够
   ```html
   <rect x="0" y="0" width="1200" height="760" fill="none" stroke="red"/>
   ```
3. **在浏览器开 DevTools**：hover SVG 元素能看到 bounding box
4. **从 0.overall.html 和 1.0Architecture.html 拷坐标**：已经验证过的模板坐标可以直接复用，只改文本

## 12. 性能 / 兼容性

- SVG 不需要 JS 渲染（不像 mermaid），打开 HTML 即可见
- 移动端浏览器全部支持，无须 polyfill
- 复制到 Confluence 也能直接显示（比 mermaid 强 —— Confluence 默认不渲染 mermaid）
- 文件体积：一张 5 层架构图大约 5-8 KB（vs mermaid 源码 ~1 KB 但需要 mermaid.min.js ~200 KB CDN）

---

## 反模式 —— 什么时候不要用 SVG

- ❌ 状态机：用 `stateDiagram-v2` 比手画 100 倍快
- ❌ 时序图：用 `sequenceDiagram`
- ❌ 简单流程（< 8 节点 / 无嵌套 / 无绕路）：mermaid `flowchart LR`
- ❌ 类图 / 数据模型：用 `classDiagram`
- ❌ 一份 doc 里超过 2 张 SVG：维护成本爆炸，请重新审视哪些其实可以降级到 mermaid
