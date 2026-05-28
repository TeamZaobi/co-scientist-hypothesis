# 假设锤炼最终报告模板

## 报告结构

---

# {研究目标} — 假设锤炼报告

**生成日期**: {date}
**迭代轮次**: {iterations_completed}
**活跃假设**: {active_count} / 初始 {initial_count}
**最高 Elo**: {top_elo}

---

## 1. 研究目标与方法

### 1.1 研究问题
{research_goal}

### 1.2 方法概述
本报告采用 Co-Scientist 式多智能体假设锤炼方法（Gottweis et al., Nature, 2026），通过 {iterations_completed} 轮迭代的生成-辩论-进化循环，从初始 {initial_count} 个假设中筛选和锤炼出以下高质量研究假设。

方法边界：本报告中的 Elo、阈值、状态 schema 和脚本流程是本 skill 的本地实现选择；它们用于复现 Co-Scientist 的核心思想，不等同于论文公开的内部系统参数。

### 1.3 配置参数
| 参数 | 值 |
|------|-----|
| 初始假设数 | {initial_hypotheses} |
| 迭代轮次 | {iterations_completed} |
| 锦标赛轮数/迭代 | {tournament_rounds} |
| Top-K 进化 | {top_k_evolve} |
| 最终 K 值 | {final_k_factor} |

---

## 2. Top-N 假设 (按 Elo 排名)

### 假设 #1: {hypothesis_title}

**Elo**: {elo} | **排名稳定性**: {stability} | **风险等级**: {risk_level}

**陈述**: {hypothesis_text}

**机制**: {mechanism}

**通俗解释**: {explanation}

**文献支撑**:
- [C1] {citation_1}
- [C2] {citation_2}

**可检验预测**:
1. {prediction_1}
2. {prediction_2}

**建议实验设计**:
- 方法: {method}
- 对照: {controls}
- 预期结果: {expected_outcomes}
- 预估时间: {timeline}

**进化历史**:
```
H{parent_1} (Elo: {parent_elo}) 
  ├── [进化策略: {strategy}]
  └── → H{current} (Elo: {current_elo})
```

**关键批判与回应**:
- 批判: {critique}
- 回应/改进: {response}

---

*(对每个 Top-N 假设重复以上结构)*

---

## 3. 假设空间分析

### 3.1 方向覆盖

| 方向 | 假设数 | 最高 Elo | 代表假设 |
|------|--------|---------|---------|
| {direction_1} | {count} | {elo} | {representative} |
| {direction_2} | {count} | {elo} | {representative} |

### 3.2 未探索方向

以下方向在当前假设池中未被充分覆盖，可能值得未来探索：
1. {unexplored_1}
2. {unexplored_2}

### 3.3 关键争议

| 争议焦点 | 正方假设 | 反方假设 | 当前证据倾向 |
|---------|---------|---------|------------|
| {debate_topic} | {pro} | {con} | {evidence_lean} |

---

## 4. 进化谱系图

```
Generation 1 (初始)
├── H001 (Elo: 1500 → 1556) ─── 存活
│   ├── H001-E1 (组合 H001+H003, Elo: 1634) ─── Top 1
│   └── H001-E2 (深化, Elo: 1521) ─── 存活
├── H002 (Elo: 1500 → 1320) ─── 淘汰 (第2轮)
├── H003 (Elo: 1500 → 1589) ─── 存活
│   └── H003-E1 (变异, Elo: 1567) ─── 存活
├── H004 (Elo: 1500 → 1380) ─── 淘汰 (非原创)
└── ...
```

---

## 5. Elo 分数演化

```
Elo
1700 ┤
     │                              ╭── H001-E1
1600 ┤                         ╭───╯
     │                    ╭───╯
1500 ┤───────────────────╯──────────── H003
     │         ╲
1400 ┤          ╲──────── H002 (淘汰)
     │
1300 ┤
     └──────────────────────────────────────
     Round 1    Round 2    Round 3    Round 4
```

---

## 6. 方法论透明度

### 6.1 计算成本
- 总迭代轮次: {iterations}
- 总对决次数: {total_matchups}
- 总假设生成数: {total_generated}
- 总假设淘汰数: {total_eliminated}

### 6.2 局限性
- 文献检索范围: {literature_scope}
- 未覆盖的文献类型: {uncovered_literature}
- 潜在偏差: {potential_biases}
- Elo 分数的局限: 反映相对质量，非绝对正确性

### 6.3 科学家反馈摘要
| 轮次 | 反馈类型 | 内容 | 影响 |
|------|---------|------|------|
| {round} | {type} | {content} | {impact} |

---

## 7. 下一步建议

### 7.1 优先验证
1. {priority_experiment_1}
2. {priority_experiment_2}

### 7.2 补充探索
1. {supplementary_direction_1}
2. {supplementary_direction_2}

### 7.3 协作建议
- 需要的实验能力: {experimental_capabilities}
- 建议的合作方向: {collaboration_suggestions}

---

## 附录

### A. 完整假设列表
*(所有假设的简要列表，含 ID、Elo、状态)*

### B. 文献引用
*(所有引用的完整列表)*

### C. 锦标赛详细记录
*(可选，链接到详细对决记录文件)*
