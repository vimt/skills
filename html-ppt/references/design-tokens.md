# 设计 Token

这份文档列出整套设计语言的可调旋钮。**改主题色就改这里**，CSS 其他部分都通过 `var(--xxx)` 引用。

完整的 `:root { ... }` 已经定义在 `assets/skeleton.html` 顶部，直接拷过去即可。下面是每个 token 的语义说明。

## 配色（最常用）

| Token | 值 | 用途 |
|---|---|---|
| `--blue` / `--blue-soft` | `#2563eb` / `#eaf1ff` | **主色调**。slide-label、节点强调、note 默认边框、cmd-pill |
| `--green` / `--green-soft` | `#0f8a5f` / `#e8f7ef` | 成功 / 正向 / OK 类信息 |
| `--amber` / `--amber-soft` | `#b7791f` / `#fff4df` | 警告 / 需注意 / "踩过的坑" |
| `--red` / `--red-soft` | `#c2413a` / `#fff0ee` | 错误 / 中断 / 高优先级 |
| `--purple` / `--purple-soft` | `#6d5bd0` / `#f0edff` | 第二强调色（少用，避免视觉过载） |

**用色原则**：一张 slide 内主色（blue）+ 1 个辅助色就够了。同时出现 3 种以上 box 颜色会显得花哨。

## 中性色（文字 / 边框 / 背景）

| Token | 值 | 用途 |
|---|---|---|
| `--ink` | `#1f2937` | 主文字、标题 |
| `--muted` | `#667085` | 副标题、说明文字、`slide-desc` |
| `--line` | `#d7dde8` | 实线边框 |
| `--soft-line` | `#e8edf5` | 软边框（box / section / table） |
| `--bg` | `#f6f8fb` | 页面底色（实际由 body 的 linear-gradient 接管） |
| `--paper` | `#ffffff` | section 背景 |
| `--paper-soft` | `#fbfcff` | box / summary-item / layer 背景 |

文字层级建议：
- `h1` / `slide-title` → 默认 `--ink`
- 正文 → 默认 `--ink`
- 描述 / 提示 → `--muted`
- box 内文字小字 → `#5d6b82` 或 `#344054`（深一点的灰）

## 字体

```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
```

不用 web font。这套字体栈在 Mac/Windows/iOS/Android 上都能拿到合理的中文字体（PingFang / 微软雅黑），同时英文走 SF/Segoe。

代码字体：`ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`。

## 字号梯度

| 用途 | 字号 |
|---|---|
| `h1`（hero 标题） | 32px |
| `slide-title` (h2) | 22px |
| `h3` | 17px |
| 正文 | 默认 16px |
| `subtitle` / `box` 正文 | 15px / 14px |
| `slide-desc` / table / note | 13px / 14px |
| `cmd-pill` / `layer-desc` | 11-12px |
| `kicker` / `slide-label` | 11-13px（用 letter-spacing 拉开） |

## 圆角 / 阴影

| Token | 值 | 用途 |
|---|---|---|
| `--radius` | `8px` | 默认圆角（box / note / table） |
| section / layer / hero | `10px` / `12px` / `12px` | 容器圆角略大于内部元素 |
| `--shadow` | `0 10px 30px rgba(31, 41, 55, 0.08)` | 浮起感（hero / section） |
| node 阴影 | `0 1px 2px rgba(31, 41, 55, 0.03)` | 极轻微，只为分层 |

## 间距

- 页面外边距：`padding: 28px 24px 72px`
- section 之间：`<hr class="sep">` + `margin: 36px auto`
- section 内边距：`padding: 28px`
- grid gap：`14px`
- layer 之间：用 `.layer-divider`（蓝色↓箭头）替代普通间距

## Mermaid 主题变量

`assets/skeleton.html` 已经配好：

```js
themeVariables: {
  fontFamily: '-apple-system, BlinkMacSystemFont, "PingFang SC", ...',
  primaryColor: '#eaf1ff',        // ≈ --blue-soft
  primaryBorderColor: '#9bbcff',  // 比 --blue 浅一点
  primaryTextColor: '#1f2937',    // = --ink
  lineColor: '#475467',           // 中灰
  secondaryColor: '#fff8d8',
  tertiaryColor: '#f0edff'        // ≈ --purple-soft
}
```

**不要改这些 mermaid 变量**——它们已经和整体 token 对齐，改了会显得 mermaid 图与外部配色脱节。

## 响应式

```css
@media (max-width: 900px) {
  .grid-2, .grid-3, .summary-grid { grid-template-columns: 1fr; }
  section { padding: 18px; }
  h1 { font-size: 26px; }
}
```

只塌 grid + 缩 section padding + 缩 h1。**不动 layer**——layer 是为大屏架构图设计的，移动端横向滚动比强行换行可读性更好。
