# 假设状态持久化 Schema

## 目的

在 Claude Code 环境中，假设状态需要在多轮交互间持久化。使用 JSON 文件存储完整的假设池状态、Elo 历史和进化谱系。

注意：这是本 skill 的本地执行 schema，用来模拟 Co-Scientist 的 shared memory / context memory，不是论文公开的接口格式。

## 文件结构

```
{project_dir}/.co-scientist/
├── state.json              # 主状态文件
├── hypotheses/             # 每个假设的详细文件
│   ├── H001.json
│   ├── H001-E1.json
│   └── ...
├── tournaments/            # 锦标赛记录
│   ├── round-1.json
│   ├── round-2.json
│   └── ...
├── meta-reviews/           # 全局分析记录
│   ├── iteration-1.json
│   └── ...
├── feedback/               # 用户反馈记录
│   ├── feedback-1.json
│   └── ...
└── report/                 # 最终输出
    └── final-report.md
```

## state.json Schema

```json
{
  "version": "1.0.0",
  "created_at": "2026-05-28T10:00:00Z",
  "updated_at": "2026-05-28T12:30:00Z",
  "research_goal": "核心研究问题",
  "domain": "biomedical",
  "config": {
    "initial_hypotheses": 15,
    "max_iterations": 4,
    "top_k_evolve": 5,
    "tournament_rounds": 3,
    "elo_k_factor": 32,
    "elo_k_decay": 0.8,
    "proximity_threshold": 0.85
  },
  "current_iteration": 2,
  "current_phase": "RANK",
  "hypothesis_pool": {
    "active": ["H001", "H001-E1", "H003", "H005", "H007"],
    "eliminated": ["H002", "H004"],
    "dormant": ["H006"]
  },
  "elo_rankings": [
    {"id": "H001-E1", "elo": 1634, "rank": 1},
    {"id": "H003", "elo": 1589, "rank": 2}
  ],
  "iteration_history": [
    {
      "iteration": 1,
      "hypotheses_generated": 15,
      "hypotheses_evolved": 5,
      "hypotheses_eliminated": 3,
      "top_elo": 1587,
      "avg_elo": 1502,
      "stability": 0.6
    }
  ],
  "termination_reason": null
}
```

## 单个假设 Schema (hypotheses/H001.json)

```json
{
  "id": "H001",
  "text": "假设的完整陈述",
  "explanation": "通俗易懂的解释",
  "mechanism": "提出的机制描述",
  "literature_grounding": [
    {
      "citation_id": "C1",
      "title": "论文标题",
      "authors": "作者",
      "year": 2024,
      "source": "期刊/URL",
      "relevance": "与假设的关联说明"
    }
  ],
  "testable_predictions": [
    "如果该假设成立，则应观察到...",
    "如果该假设不成立，则..."
  ],
  "experimental_design": {
    "method": "建议的验证方法",
    "controls": ["对照组设计"],
    "expected_outcomes": ["预期结果"],
    "timeline": "预估时间"
  },
  "metadata": {
    "generation_mode": "literature_driven",
    "generation_round": 1,
    "risk_level": "moderate",
    "novelty_claim": "相对于现有文献的新颖之处",
    "domain_tags": ["tag1", "tag2"]
  },
  "elo_history": [
    {"iteration": 1, "round": 1, "elo": 1500},
    {"iteration": 1, "round": 2, "elo": 1532},
    {"iteration": 1, "round": 3, "elo": 1556}
  ],
  "current_elo": 1556,
  "lineage": {
    "parent_ids": [],
    "children_ids": ["H001-E1", "H001-E2"],
    "evolution_strategy": null,
    "generation_context": "从文献空白推导"
  },
  "reflections": [
    {
      "iteration": 1,
      "assessment": "moderate",
      "strengths": ["..."],
      "weaknesses": ["..."],
      "improvement_suggestions": ["..."]
    }
  ],
  "status": "active",
  "created_at": "2026-05-28T10:05:00Z",
  "last_modified": "2026-05-28T11:30:00Z"
}
```

## 锦标赛记录 Schema (tournaments/round-1.json)

```json
{
  "iteration": 1,
  "round": 1,
  "k_factor": 32,
  "matchups": [
    {
      "match_id": 1,
      "hypothesis_a": "H001",
      "hypothesis_b": "H003",
      "winner": "H001",
      "reasoning": "H001 在新颖性和可检验性上优于 H003...",
      "dimension_breakdown": {
        "novelty": "A",
        "correctness": "draw",
        "testability": "A",
        "impact": "B",
        "grounding": "draw",
        "safety": "draw"
      },
      "elo_before": {"A": 1500, "B": 1500},
      "elo_after": {"A": 1516, "B": 1484}
    }
  ],
  "rankings_after": [
    {"id": "H001", "elo": 1532, "rank": 1, "matches_played": 4, "wins": 3, "losses": 1}
  ],
  "stability_score": 0.6
}
```

## 使用方式

### 创建新会话
```bash
# Supervisor 在 Phase 0 创建
mkdir -p .co-scientist/hypotheses .co-scientist/tournaments .co-scientist/meta-reviews .co-scientist/feedback .co-scientist/report
# 写入 state.json
```

### 恢复会话
```bash
# 读取 state.json，确定当前进度
# 从 current_iteration 和 current_phase 恢复执行
```

### 更新状态
每个 Phase 完成后，更新 state.json 的 current_phase 和相关数据。

## 注意事项

- 所有文件使用 UTF-8 编码
- 时间戳使用 ISO 8601 格式
- Elo 分数保留整数
- 假设 ID 格式: `H{number}` (原始) 或 `H{number}-E{evolution_round}` (进化后)
- 状态文件在每个 Phase 结束时更新，确保可恢复性
