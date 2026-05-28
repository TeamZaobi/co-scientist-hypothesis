# 领域适配指南

## 给使用者

### 快速开始

1. 安装 skill（复制到你的 `~/.agents/skills/` 目录）
2. 触发：对 Claude Code 说"帮我锤炼一下关于 X 的研究假设"
3. 系统会问你研究目标和领域，选择已有领域或 `general`

### 已有领域配置

| domain_id | 适用场景 | 特化能力 |
|-----------|---------|---------|
| `biomedical` | 药物发现、靶点识别、疾病机制 | PubMed 检索、安全性评估、临床转化 |
| `cs-ml` | 算法机制、模型改进、系统设计 | arXiv 检索、消融实验设计、scaling 分析 |
| `general` | 任何领域（无特化） | 通用 WebSearch、标准六维评估 |

---

## 给贡献者：添加新领域

### 步骤

1. 复制 `domains/_template.yaml` 为 `domains/<your-domain>.yaml`
2. 填入你的领域信息（见下方各节说明）
3. （可选）在 `examples/` 下添加一个该领域的示例

### 你需要填什么

**必填**（没有这些，领域配置没有意义）：
- `domain_id` + `domain_name` — 标识
- `literature.primary_sources` — 你的领域用什么文献源
- `evaluation.extra_dimensions` — 你的领域特有的评估维度
- `generation.domain_prompt` — 告诉 Generation Agent 你的领域假设长什么样

**推荐填**（显著提升质量）：
- `reflection.extra_critique_points` — 你的领域常见的假设陷阱
- `domain_knowledge.known_pitfalls` — 新手容易犯的错
- `evolution.extra_strategies` — 你的领域特有的假设改进方式

**可选**（锦上添花）：
- `output.extra_report_sections` — 报告中的领域特定章节
- `domain_knowledge.gold_standard_methods` — 验证假设的标准方法
- `evaluation.dimensions` 的权重调整 — 你的领域更看重什么

### 设计原则

1. **只写领域特有的东西** — 通用逻辑（Elo、状态管理、工作流）由引擎处理
2. **写"为什么"而非"怎么做"** — 引擎知道怎么做，你告诉它你的领域看重什么
3. **宁可多写 pitfalls** — Reflection Agent 的质量直接取决于它知道多少领域陷阱
4. **保持可演进** — 你可以随时更新 yaml，不影响引擎和其他领域

### 示例：材料科学领域（骨架）

```yaml
domain_id: "materials"
domain_name: "材料科学"
description: "聚焦新材料设计、性能预测、合成路径的假设锤炼"

literature:
  primary_sources:
    - type: "websearch"
      config:
        query_suffix: "site:nature.com/nmat OR site:sciencedirect.com"
    # 如果有 Materials Project API 的 MCP server:
    # - type: "custom_mcp"
    #   config: { server: "materials-project" }

evaluation:
  extra_dimensions:
    - name: "synthesizability"
      weight: 0.15
      description: "能否用现有合成方法制备"
    - name: "stability"
      weight: 0.10
      description: "热力学和动力学稳定性"

evolution:
  extra_strategies:
    - name: "composition_variation"
      description: "系统变化元素组成探索性能边界"
    - name: "structure_analogy"
      description: "从已知结构类比推导新材料"

domain_knowledge:
  known_pitfalls:
    - "DFT 计算预测 ≠ 实验可合成"
    - "单晶性能 ≠ 多晶/薄膜性能"
    - "室温稳定 ≠ 工作条件稳定"
```

---

## 给维护者：长期演进策略

### 引擎更新 vs 领域更新

```
引擎更新（你做）:
├── Elo 机制改进（如引入 Glicko-2）
├── 新的 Agent 角色（如 Experiment-Design Agent）
├── 工作流优化（如并行度提升）
├── 脚本 bug 修复
└── 新的通用进化策略

领域更新（各领域贡献者做）:
├── 新的文献源接入
├── 评估维度调整
├── 领域知识更新（新的 pitfalls、新的方法）
└── 示例更新
```

**关键约束**：引擎更新不能破坏已有的 domain yaml 格式。如果需要加新字段，必须有默认值（向后兼容）。

### 版本策略

- 引擎版本：`SKILL.md` 头部的 `version` 字段
- 领域配置无版本（随时可更新，不影响其他人）
- 如果引擎的 yaml schema 有 breaking change → 在 `_template.yaml` 头部标注 `schema_version`

### 什么时候才需要拆出新 skill

当一个领域的需求**超出了"配置覆盖"能表达的范围**时：

| 信号 | 含义 | 动作 |
|------|------|------|
| 需要新的 Agent 角色 | 超出引擎能力 | 考虑新 skill |
| 需要执行代码分析实验数据 | 超出假设锤炼范畴 | 新 skill（如 Robin 的 Finch） |
| 需要连接外部实验室设备 | 完全不同的系统 | 新 skill |
| 只是换文献源/换评估维度/换术语 | 配置能搞定 | 加 yaml |

**你之前说的 medical-discovery 场景**：如果只是"用 PubMed 替代 WebSearch + 加安全性维度 + 加药物重定位策略"→ `biomedical.yaml` 就够了。如果需要"执行 RNA-seq 分析 + 构建知识图谱 + 对接 ClinicalTrials.gov API"→ 那确实需要新 skill，但那个 skill 调用本 skill 作为假设锤炼子流程。

### 推广路径

```
阶段 1（现在）: 你自己用，积累 biomedical + cs-ml 两个领域配置
阶段 2（验证）: 推给 1-2 个朋友，让他们写自己的 domain yaml，收集反馈
阶段 3（稳定）: yaml schema 稳定后，发布到 clawhub 或 GitHub
阶段 4（生态）: 如果某个领域的 yaml 不够用了，再拆出领域 skill
```
