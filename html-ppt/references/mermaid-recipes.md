# Mermaid 配方

用户最看重的就是**图**——架构图、时序图、状态图等。mermaid 是首选工具：可维护、可 diff、和整体配色一致。

骨架已经在 `assets/skeleton.html` 配好了主题（浅蓝系），所有图直接放 `.diagram > .mermaid` 容器里就行。

## 容器模板

```html
<div class="diagram">
  <div class="mermaid">
    <!-- mermaid 源码放这里 -->
  </div>
</div>
```

> **写 mermaid 源码时不要在前面留缩进**——mermaid 对前导空白敏感。源码顶格写就行（HTML 缩进只缩 `<div>` 标签）。

## 1. flowchart —— 流程 / 架构

最通用，**主推**。横向 `LR` 比 `TD` 更适合 16:9 浏览。

```mermaid
flowchart LR
    A[需求输入] --> B{Intent 识别}
    B -->|普通 Chat| C[直接回复]
    B -->|数字员工指令| D[Task Center]
    D --> E[Coding Agent]
    D --> F[Test Agent]
    E --> G[(Workspace)]
    F --> G

    classDef emphasis fill:#eaf1ff,stroke:#2563eb,stroke-width:2px
    classDef storage fill:#fff8d8,stroke:#b7791f
    class D emphasis
    class G storage
```

**节点形状速查**：

| 写法 | 形状 | 用途 |
|---|---|---|
| `A[文本]` | 矩形 | 默认 |
| `A(文本)` | 圆角矩形 | 处理步骤 |
| `A([文本])` | 体育场 | 开始/结束 |
| `A[[文本]]` | 子流程 | 子模块 |
| `A[(文本)]` | 柱状 | 数据库/存储 |
| `A((文本))` | 圆 | 接驳点 |
| `A>文本]` | 旗帜 | 标记 |
| `A{文本}` | 菱形 | 判断 |

**箭头**：

```
A --> B          实线箭头
A --o B          实线圆头（关联）
A --x B          实线 X 头（破坏 / 阻断）
A -.-> B         虚线箭头（异步 / 可选）
A ==> B          粗实线（强调）
A -->|标签| B    带标签
```

**子图**（圈起一组节点）：

```mermaid
flowchart LR
    subgraph Frontend
        UI[UI]
        Router[Router]
    end
    subgraph Backend
        API[API]
        DB[(DB)]
    end
    UI --> API
    API --> DB
```

**classDef 配色**（和整体设计一致）：

```
classDef emphasis fill:#eaf1ff,stroke:#2563eb,stroke-width:2px,color:#1f2937
classDef warn     fill:#fff4df,stroke:#b7791f,color:#1f2937
classDef ok       fill:#e8f7ef,stroke:#0f8a5f,color:#1f2937
classDef danger   fill:#fff0ee,stroke:#c2413a,color:#1f2937
classDef storage  fill:#fff8d8,stroke:#b7791f,color:#1f2937
classDef muted    fill:#fbfcff,stroke:#d7dde8,color:#667085
```

## 2. sequenceDiagram —— 时序图

用于跨模块协作 / API 调用链路。

```mermaid
sequenceDiagram
    participant H as 人类 PM/Dev
    participant P as Portal
    participant DA as Coding Agent
    participant TA as Test Agent
    participant W as Workspace

    H->>P: 1. PRD 就绪
    P->>DA: 2. 调度 PRD Review
    DA->>W: 3. 读 prd.md
    DA-->>P: 4. status: pass

    Note over P,DA: Phase 1 完成

    P->>TA: 5. 调度 test_run
    TA->>W: 6. clone / pull
    TA->>TA: 7. 设计 + 执行
    TA-->>P: 8. status: pass/fail
    P-->>H: 9. 推送结果
```

**箭头**：
- `A->>B`：实线带箭头（同步调用）
- `A-->>B`：虚线带箭头（响应 / 异步通知）
- `A-)B`：开口箭头（fire-and-forget）
- `Note over A,B: 文本`：跨参与者的备注框
- `loop` / `alt` / `par` / `opt`：循环 / 分支 / 并行 / 可选块

**示例：alt 分支**

```mermaid
sequenceDiagram
    Client->>Server: request
    alt 缓存命中
        Server-->>Client: 200 (cached)
    else 缓存未命中
        Server->>DB: query
        DB-->>Server: rows
        Server-->>Client: 200 (fresh)
    end
```

## 3. classDiagram —— 类图 / 接口结构

适合表达数据结构、interface 关系。

```mermaid
classDiagram
    class Task {
        +string id
        +TaskKind kind
        +TaskStatus status
        +run()
        +cancel()
    }
    class CodingAgent {
        +executePRDReview()
        +executeFeatureDev()
    }
    class TestAgent {
        +designCases()
        +runTests()
    }

    Task <|-- CodingTask
    Task <|-- TestTask
    CodingAgent ..> CodingTask : 处理
    TestAgent ..> TestTask : 处理
```

**关系**：`<|--` 继承、`*--` 组合、`o--` 聚合、`-->` 关联、`..>` 依赖、`..|>` 实现。

## 4. erDiagram —— 实体关系

数据库表 / 实体关系建模。

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : "ordered in"
    USER {
        string id PK
        string email UK
        timestamp created_at
    }
    ORDER {
        string id PK
        string user_id FK
        decimal amount
    }
```

**基数**：`||` 强制一、`o|` 零或一、`|{` 强制多、`o{` 零或多。

## 5. stateDiagram —— 状态机

非常适合任务状态流转、UI 状态等。

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Running : start
    Running --> Done : success
    Running --> Failed : error
    Failed --> Pending : retry
    Done --> [*]

    state Running {
        [*] --> Loading
        Loading --> Processing
        Processing --> [*]
    }
```

## 6. gantt —— 甘特图（演进路线）

适合放在"Phase 1/2/3"演进策略页。

```mermaid
gantt
    title 演进路线
    dateFormat YYYY-MM-DD
    axisFormat %m月
    section Phase 1 基础建设
        文件契约定义     :a1, 2026-05-01, 30d
        Agent 独立能力   :a2, after a1, 45d
    section Phase 2 串联
        Portal 实例化    :b1, after a2, 30d
        闭环验证         :b2, after b1, 20d
    section Phase 3 规模化
        跨团队复用       :c1, after b2, 60d
```

> **⚠️ gantt 渲染陷阱**：mermaid gantt 在窄容器（< 1000px）里容易把所有 task bar 挤在 X 轴左半段、月份标签全部黏在一起。如果你的 doc 容器是 `.diagram` 这种默认宽度，**多 section 的 gantt 大概率会挤**。当 task ≥ 6 或时间跨度 ≥ 6 月时，直接改用手写 SVG gantt（见 `svg-recipes.md`），完全可控。

## 7. journey —— 用户旅程

不太常用，但表达"用户体验流程 + 情绪分"很好。

```mermaid
journey
    title PM 提需求的旅程
    section 描述需求
        在 IM 描述: 5: PM
        Agent 追问: 3: PM, Agent
    section PRD 生成
        生成 PRD: 4: Agent
        Review: 5: PM, Agent
```

## 通用建议

1. **图复杂度上限**：单张图节点 ≤ 15 个。多了换成"层级 layer + 多张子图"。
2. **优先 LR**（从左到右）：网页阅读习惯是横向，TD（从上到下）会让 slide 高度爆炸。
3. **不要 inline label 颜色**：用 `classDef` 统一管理，便于改色。
4. **想用更精致的"分层箭头 + 跨层连接"**（参考 `0.overall.html` slide 3、`1.0Architecture.html` slide 1 那种）：那种用手写 SVG，见 `svg-recipes.md`。mermaid 在这种场景下渲染不够稳。
5. **HTML 转义**：mermaid 里要写 `<` `>` `&` 时，用 `#lt;` `#gt;` `#amp;`。
6. **虚线带标签必须前后加空格**：`A -. label .-> B`，**不要**写成 `A -.label.-> B` —— mermaid 解析器会把 `label.->` 里的 `.->` 贪婪匹配为边的结束符，吞掉 label 最后一个字符（例如 `need_bug_fix` 会被显示成 `need_bug_fi`）。实线带标签 `A --label--> B` 也建议加空格 `A -- label --> B` 防止类似贪婪问题。

## 什么时候放弃 mermaid 改用 SVG

下面任何一条命中就该换 SVG（详见 `svg-recipes.md`）：

- 需要**多层嵌套**：盒子里套盒子，且内层要紧凑对齐（mermaid subgraph 永远松散）
- 需要**跨层绕路连线**：比如"右下角绕外圈回到左上角"，mermaid 完全做不到
- 需要**颜色 + 虚实编码语义**：红虚线=中断 / 灰虚线=回流 / amber=控制面，且要并存
- 需要**精确控制图例位置**：底部固定一行图例
- 是这份 doc 的**封面级总览图**（值得花时间，长期维护）

反过来——简单流程图、时序图、状态机、数据模型——**都用 mermaid**，SVG 是过度工程。
