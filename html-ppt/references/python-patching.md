# Python patching：用脚本而不是 Edit 改 HTML

迭代修改这类长 HTML（中文 + 全角标点 + 多段 SVG）时，Edit 工具的精确匹配机制是个坑。这份笔记是从实战踩坑里固化出来的「为什么 / 何时 / 怎么写」。

## 为什么 Edit 不行

实测踩过的坑（按出现频率排）：

1. **全角 vs 半角标点不可见差异**：屏幕上 `:` 和 `：` 几乎一样，但匹配按字节走会失败。复制源文件里的中文段落到 `old_string` 时手工誊抄会把 `（`「打成 `(`、`、` 打成 `,`、`：` 打成 `:`。Edit 失败信息只说 "String to replace not found"，不告诉你哪一字符不一样。
2. **每改一段就要重读取下一段**：改了文件后行号变了，下一段 `old_string` 要重新从最新文件读，否则白白浪费一轮。
3. **大段 SVG 重写**：上百行 SVG 一次性塞 `old_string` + `new_string`，任何一个 typo 整段 fail。
4. **坐标位移**：viewBox 高度 +40 后下面所有 `y="..."` `y1="..."` 都要 +40，手工不漏一个不可能。

简单原则：**1-2 处小改动用 Edit；3 处以上、或涉及中文/SVG，写 Python**。

## 推荐写法：按行替换（不写 old_string）

**核心思路**：Read 文件拿到 line range（例如"Slide 5 主 SVG 在 866-1047 行"），脚本里直接按行号替换，**不需要 old_string**，没有字符匹配问题。

唯一要遵守的纪律：**多个替换时按行号从大到小处理**，这样上面的 line range 不会因下面的改动而失效。

```python
#!/usr/bin/env python3
"""Patch slides.html — 多处按行替换"""

path = "/abs/path/to/slides.html"
with open(path, "r", encoding="utf-8") as f:
    lines = f.read().splitlines(keepends=True)

def replace_lines(start, end, new_block, label):
    """1-indexed, inclusive。new_block 可以是 '' 用来删除。"""
    global lines
    old_n = end - start + 1
    new_lines = new_block.splitlines(keepends=True) if new_block else []
    # 验证 new_block 末尾有换行(避免和下一行黏一起)
    if new_lines and not new_lines[-1].endswith("\n"):
        new_lines[-1] += "\n"
    lines[start-1:end] = new_lines
    delta = len(new_lines) - old_n
    print(f"[ok] {label} (lines {start}-{end}, {old_n}→{len(new_lines)} 行, Δ{delta:+d})")

# ════ 关键:从大行号往小行号做,避免上面的 range 因下面的改动失效 ════

# 1) 末尾删一节(行号最大,先做)
replace_lines(1052, 1071, "", "删除 Slide 5 末尾 Skynet 差异表")

# 2) 中间替换 sequence diagram
replace_lines(1163, 1194, """sequenceDiagram
    actor U as 入口
    participant DW as DWM
    participant SBX as Sandbox API Server
    U->>DW: 触发事件
    DW->>SBX: gRPC CreateSandbox
    SBX-->>DW: stream JSON line
""", "Slide 5 sequence diagram")

# 3) 前面替换主 SVG(行号最小,最后做)
replace_lines(866, 1047, open("/tmp/new_main_svg.svg").read(), "Slide 5 主 SVG 整段重画")

with open(path, "w", encoding="utf-8") as f:
    f.writelines(lines)

print("\n=== DONE ===")
```

跑：

```bash
python3 /tmp/patch_slides.py
```

### 为什么按行替换更稳

- **没有 old_string** → 没有全角/半角踩坑机会
- **行号取自 Read 的结果** → 直接复制粘贴，没有手抄环节
- **从大到小处理** → 上面的行号不受下面改动影响，可以一次性把多个 range 写出来
- **大段 SVG 重写**特别合适——`new_block` 可以从外部文件 `open(...)read()`，不用塞进 Python 字符串

### 安全护栏（可选但推荐）

按行替换的风险是：**如果行号取错了，会静默改错位置**。加一个内容校验：

```python
def replace_lines(start, end, new_block, label, expect_contains=None):
    global lines
    if expect_contains:
        snippet = "".join(lines[start-1:end])
        assert expect_contains in snippet, \
            f"[FAIL] {label}: line {start}-{end} 不含 '{expect_contains}',行号取错了?"
    # ... 后续逻辑同上

replace_lines(866, 1047, new_svg, "主 SVG", expect_contains="DWM · Digital Worker Management")
```

`expect_contains` 是文件里那段独有的标志串（例如该 SVG 里的某个组件标题），中文也没关系——因为只是判断 `in`，不要求精确匹配整段。

## 何时还需要 old_string 替换

按行替换覆盖不到的场景：

1. **跨多处的术语统一**（`tenant` → `team`，全文 20 处）—— 行号不连续，用 `c.replace(...)`：
   ```python
   text = "".join(lines)
   n = text.count("tenant")
   text = text.replace("tenant", "team")
   print(f"[ok] tenant → team ×{n}")
   lines = text.splitlines(keepends=True)
   ```
2. **改一句话里的一个词**（`Work Task` → `Task`）—— 比起算行号 + 整行重写，直接 `str.replace(old, new)` 更省事。这种短 ASCII 串没有标点踩坑风险。

混用两种方式时，**先做 `replace()` 类（不改变行数），再做 `replace_lines()` 类（按行号 从大到小）**——保持行号稳定。

## 关键调试技巧

### 行号取错怎么办

跑完发现改错位置（或某段莫名消失），第一反应是 `git diff` 看实际改了哪几行。

如果是行号偏移，重新 Read 文件确认真实行范围（很可能脚本里两个 range 顺序写反了——下面的改动先做、把上面 range 推走了）。

### `expect_contains` fail 时

assert 信息里有 label 和实际 snippet（自己 print 出来）。最常见原因：

- 中间有过别的脚本/Edit 改动，行号已经不准
- `start` / `end` 多写或少写了一行

直接重新 Read 取新范围。

### 长 new_block 怎么管理

塞进 Python 三引号字符串 OK，但超过 ~50 行就难看清。两个办法：

```python
# A) 外部文件,脚本里 open
replace_lines(866, 1047, open("/tmp/new_slide5_svg.svg").read(), "主 SVG")

# B) 用 textwrap.dedent + 模板字符串(变量插值)
import textwrap
new_block = textwrap.dedent(f"""\
    <svg viewBox="0 0 {W} {H}">
      ...
    </svg>
""")
```

外部文件 (A) 适合稳定的大块；模板插值 (B) 适合带参数的小块。

## 何时还是用 Edit

不是所有情况都要写脚本：

- **改一个数字 / 一个 class / 一句话短句**：Edit 一行命令，写脚本是脱裤子放屁
- **加一节内容到已知锚点后**：Edit 在 ASCII 锚点后插入，不容易踩坑

判断标准：**改动 ≥ 3 处，或改动包含大段中文/SVG → Python；改动 ≤ 2 处且都是 ASCII 短串 → Edit**。

## 不要做的事

- ❌ **不要 commit `/tmp/patch_*.py`** — 临时脚本，跑完即弃
- ❌ **不要从小行号往大行号做替换** — 上面改完，下面的行号全错
- ❌ **不要用 sed / awk 替代** — 多行匹配 / 全角标点都比 Python 难处理
- ❌ **不要不带 `expect_contains` 校验 + 不带 `git diff` 验证就跑大段替换** — 静默改错位置是这套方法的唯一风险点
