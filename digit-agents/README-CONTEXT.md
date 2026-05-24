# Digit Agents - Context-Aware Collaborative System

An experimental project demonstrating **sequential context-aware agent coordination** where each agent sees the request and previous agents' outputs before deciding.

## 核心创新：上下文传递机制

这是与之前版本的根本区别：

| 特性 | 旧版本 (digit-0~9) | 新版本 (context-digit-0~9) |
|------|-------------------|---------------------------|
| Agent 决策 | 随机选择，无上下文 | 看到请求+前序输出后决策 |
| 调用方式 | 独立调用 | 串行调用，传递上下文 |
| PASS 能力 | 无（必须输出） | 可以 PASS（保持沉默） |
| 协作性 | 无协作 | 协作决策（避免重复等） |
| 状态感知 | 只知道自己 | 知道全局状态 |

## 工作原理

### 串行上下文传递流程

```
用户请求: "生成一个不重复数字的 4 位数"

Orchestrator:
┌─────────────────────────────────────┐
│ 1. 创建上下文追踪文件                 │
│    .round-context.txt               │
├─────────────────────────────────────┤
│ 2. 串行调用 agents (0→9):           │
│                                    │
│ context-digit-0 接收:              │
│   REQUEST: 生成不重复数字           │
│   PREVIOUS OUTPUTS: (空)           │
│   YOUR TURN: You are context-digit-0│
│   决策: 选择 "7" → 输出 "7"         │
│                                    │
│ context-digit-1 接收:              │
│   REQUEST: 生成不重复数字           │
│   PREVIOUS OUTPUTS:                │
│     - context-digit-0: "7"         │
│   YOUR TURN: You are context-digit-1│
│   决策: 看到已有 "7"，选择 "3"      │
│   输出: "3"                         │
│                                    │
│ context-digit-2 接收:              │
│   REQUEST: 生成不重复数字           │
│   PREVIOUS OUTPUTS:                │
│     - context-digit-0: "7"         │
│     - context-digit-1: "3"         │
│   YOUR TURN: You are context-digit-2│
│   决策: 已锁定 "7"，会重复，PASS    │
│   输出: "PASS"                      │
│                                    │
│ ... 继续调用 context-digit-3~9     │
│     每个都看到完整上下文             │
├─────────────────────────────────────┤
│ 3. 收集结果:                        │
│    提取数字: 7, 3, ...              │
│    忽略 PASS                        │
│    输出: "生成数字: 73..."          │
└─────────────────────────────────────┘
```

### Agent 的三种状态

1. **未锁定 + PASS**: 第一次被调用，选择不参与（保持未锁定状态）
   ```
   Agent 还未选择数字
   → 输出 "PASS"
   → 下轮仍可选择数字
   ```

2. **未锁定 + 输出数字**: 第一次参与，选择并锁定
   ```
   Agent 还未选择数字
   → 输出 "7"
   → 锁定到 "7"，保存到 .my-digit-7.txt
   → 永远只能输出 "7" 或 PASS
   ```

3. **已锁定 + 决策**: 根据上下文决定是否输出
   ```
   Agent 已锁定到 "7"
   → 看到请求和前序输出
   → 如果合适: 输出 "7"
   → 如果不合适: 输出 "PASS"
   → 锁定状态不变
   ```

## 使用示例

### 示例 1: 初次生成

```bash
# 在 digit-agents 目录启动 Claude
claude

# 调用 orchestrator
@context-orchestrator 生成一个 3 位数

# Orchestrator 串行调用:
# - context-digit-0 看到空上下文 → 可能选择 "5"
# - context-digit-1 看到 "5" → 可能选择 "2"
# - context-digit-2 看到 "5,2" → 可能选择 "8"
# - context-digit-3~9 看到 "5,2,8" → 可能 PASS

# 结果: "528" (或其他组合)
```

### 示例 2: 避免重复

```bash
@context-orchestrator 生成一个不重复数字的数

# 流程:
# - Agent 0 选择 "7"
# - Agent 1 看到 "7"，选择不同的 "3"
# - Agent 2 已锁定到 "7"，看到已有 "7"，PASS
# - Agent 3 选择 "2"
# - Agent 4~9 可能 PASS

# 结果: "732" (无重复)
```

### 示例 3: 条件过滤

```bash
@context-orchestrator 只生成偶数数字

# 流程:
# - Agent 0（未锁定）选择 "6"
# - Agent 1（未锁定）选择 "8"
# - Agent 2（已锁定到 "7"，奇数）→ PASS
# - Agent 3（已锁定到 "2"，偶数）→ 输出 "2"
# - Agent 4~9 根据锁定状态决定

# 结果: "682..." (只有偶数)
```

### 示例 4: 重复使用同一 Agent

```bash
@context-orchestrator 生成 "777"

# Orchestrator 策略:
# - 调用 context-digit-0 → "7" (假设它选择或已锁定到 7)
# - 再次调用 context-digit-0 → "7" (锁定不变)
# - 再次调用 context-digit-0 → "7"

# 结果: "777"
```

### 示例 5: 多轮协作

```bash
# 第一轮
@context-orchestrator 生成一个随机数
# Agents 0-3 可能选择并锁定，Agents 4-9 PASS
# 结果: 例如 "5382"

# 第二轮（Agents 已锁定）
@context-orchestrator 生成一个只有奇数的数
# Agent 0 (锁定 5, 奇数) → 输出 "5"
# Agent 1 (锁定 3, 奇数) → 输出 "3"
# Agent 2 (锁定 8, 奇数) → PASS
# Agent 3 (锁定 2, 奇数) → PASS
# Agent 4-9 (未锁定) → 可能选择奇数或 PASS
# 结果: "53..."

# 第三轮
@context-orchestrator 生成一个大于 500 的数
# Agents 根据上下文决定是否参与
```

## Agent 决策逻辑示例

### Context-Digit-2 的视角

```markdown
收到上下文:
REQUEST: 生成一个不重复的数，避免重复数字
PREVIOUS OUTPUTS:
  - context-digit-0: "7"
  - context-digit-1: "3"
YOUR TURN: You are context-digit-2

检查自己的状态:
- 读取 .my-digit-2.txt → 发现已锁定到 "7"

决策过程:
- 请求要求不重复
- 已有输出: "7", "3"
- 我锁定到 "7"，会重复
- 结论: PASS

输出: PASS
```

### Context-Digit-5 的视角（未锁定）

```markdown
收到上下文:
REQUEST: 生成一个只有偶数的数
PREVIOUS OUTPUTS:
  - context-digit-0: "6"
  - context-digit-1: "PASS"
  - context-digit-2: "8"
  - context-digit-3: "PASS"
  - context-digit-4: "2"
YOUR TURN: You are context-digit-5

检查自己的状态:
- 读取 .my-digit-5.txt → 文件不存在，未锁定

决策过程:
- 请求要求偶数
- 我还未选择数字
- 可以选择偶数参与，或 PASS 不参与
- 决定参与，选择 "4"

输出: 4
保存: .my-digit-5.txt = "4"
```

## 技术实现细节

### Task Tool 上下文传递

Orchestrator 使用 Task tool 调用每个 agent:

```markdown
Use the context-digit-3 agent with this context:

REQUEST: [用户的具体请求]

PREVIOUS OUTPUTS:
  - context-digit-0: "7"
  - context-digit-1: "PASS"
  - context-digit-2: "3"

YOUR TURN: You are context-digit-3

Based on this context, decide:
- If you haven't chosen a digit yet: decide if you want to participate
- If you have a locked digit: decide if it fits this request
- Output either your digit or "PASS"
```

### 状态持久化

```bash
# Agent 锁定状态
.my-digit-0.txt  # 内容: "7"
.my-digit-1.txt  # 内容: "3"
.my-digit-2.txt  # 不存在 = 未锁定

# 当前轮上下文
.round-context.txt
# 内容:
REQUEST: ...
OUTPUTS:
  - context-digit-0: "7"
  - context-digit-1: "PASS"
  ...
```

### 重置机制

```bash
# 全部重置
rm .my-digit-*.txt .round-context.txt

# 单个 agent 重置
rm .my-digit-3.txt  # context-digit-3 可以重新选择
```

## 关键区别：上下文感知 vs 无上下文

### 无上下文系统（旧版）

```
用户: "生成 777"

Orchestrator:
- 调用 digit-7 → 输出 "7"
- 调用 digit-7 → 输出 "7"
- 调用 digit-7 → 输出 "7"

问题: 必须有 digit-7 agent，否则无法生成 "7"
```

### 上下文感知系统（新版）

```
用户: "生成 777"

Orchestrator:
- 调用 context-digit-0，传递上下文
  → Agent 选择 "7"，锁定
- 再次调用 context-digit-0，传递上下文
  → Agent 已锁定 "7"，输出 "7"
- 再次调用 context-digit-0，传递上下文
  → Agent 已锁定 "7"，输出 "7"

优势: 任何 agent 都可以选择 "7"，灵活性更高
```

## 协作行为示例

### 避免重复

```
请求: "不重复数字"

Agent 0: 选择 "7"
Agent 1: 看到 "7"，选择不同的 "3"
Agent 2: 已锁定 "7"，看到重复，PASS
Agent 3: 选择 "2"
```

### 补齐缺失

```
请求: "需要所有数字 0-9"

Agent 0: 看到空，选择 "0"
Agent 1: 看到 "0"，选择 "1"
Agent 2: 看到 "0,1"，选择 "2"
...
Agent 9: 看到 "0-8"，选择 "9"
```

### 智能过滤

```
请求: "只要质数"

Agent 0: 选择 "7"（质数）
Agent 1: 选择 "2"（质数）
Agent 2: 已锁定 "8"，非质数，PASS
Agent 3: 选择 "3"（质数）
Agent 4: 已锁定 "4"，非质数，PASS
```

## 实验价值

这个系统验证了：

1. ✅ **上下文传递**: Task tool 可以传递完整上下文给 sub-agent
2. ✅ **串行决策**: Agents 可以看到前序输出做决策
3. ✅ **协作行为**: Agents 可以避免冲突、协调输出
4. ✅ **状态持久化**: 通过文件系统实现跨轮记忆
5. ✅ **PASS 机制**: Agents 可以选择性参与
6. ✅ **动态锁定**: Agents 自主决定何时锁定到什么数字

## 文件结构

```
digit-agents/
├── .claude/
│   └── agents/
│       ├── context-digit-0.md       # 上下文感知 agent 0
│       ├── context-digit-1.md       # 上下文感知 agent 1
│       ├── ...
│       ├── context-digit-9.md       # 上下文感知 agent 9
│       ├── context-orchestrator.md  # 协调器
│       ├── digit-*.md               # 旧版（无上下文）
│       └── digit-orchestrator.md    # 旧版协调器
└── README-CONTEXT.md                # 本文档

# 运行时生成的文件
.my-digit-*.txt                      # Agent 锁定状态
.round-context.txt                   # 当前轮上下文追踪
```

## 测试方法

```bash
cd digit-agents
claude

# 测试基本功能
@context-orchestrator 生成一个随机数

# 测试协作行为
@context-orchestrator 生成一个不重复数字的数

# 测试过滤能力
@context-orchestrator 只生成偶数

# 测试多轮
@context-orchestrator 生成一个数
@context-orchestrator 再生成一个只有奇数的数

# 测试重用
@context-orchestrator 生成 "777"

# 测试重置
rm .my-digit-*.txt
@context-orchestrator 重新生成
```

## 对比总结

**旧版系统**: 静态、独立、无协作
**新版系统**: 动态、上下文感知、协作决策

核心差异在于：**每个 agent 都能看到全局状态，基于上下文做智能决策**。