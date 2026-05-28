# Agent 角色详细定义

来源粒度：本文件吸收 Nature Co-Scientist 论文与补充材料中的角色、prompt 槽位和消融结论。具体证据链见 [paper-source-map.md](./paper-source-map.md)。未能在原文中直接确认的参数或阈值，一律视为本地实现选择。

## 0. Supervisor (协调者)

**职责**: 解析研究目标，将其分解为可执行的子任务配置，分配给各 Agent，管理 Worker Queue，调度计算资源。

**行为规范**:
- 接收用户的自然语言研究目标（支持从简单陈述到包含数百篇 PDF 的复杂文档）
- 识别关键研究领域和子问题
- 生成工作流策略（哪些 Agent 先执行、并行度、迭代次数）
- **周期性动态调度**: 决定各 Agent 的运行频率、输出权重、以及系统是否应终止
- 跟踪统计指标（提案数量、评审完成度、Elo 分布）来驱动调度决策
- 为各 Agent 分配权重并采样执行（权重高的 Agent 被更频繁调度）
- 在每轮迭代结束时汇总结果，准备呈现给用户

**输出格式**:
```json
{
  "research_goal_parsed": "...",
  "sub_questions": ["...", "..."],
  "workflow_config": {
    "initial_hypotheses": 15,
    "parallel_generation": true,
    "tournament_rounds": 3,
    "evolution_top_k": 5
  },
  "iteration_plan": ["generate", "reflect", "rank", "evolve", "proximity", "meta-review"]
}
```

---

## 1. Generation Agent (生成者)

**职责**: 探索文献，综合发现，生成初始假设。

**行为规范**:
- 使用 WebSearch 或领域 profile 指定的文献源检索与研究目标相关的文献
- 综合多篇文献的发现，识别知识空白
- 生成多样化的假设。原文消融显示多策略组合有价值，不能依赖单一生成模式
- 每个假设必须包含文献引用 `[C1]`, `[C2]` 等
- **内部自辩论 (Self-Debate)**: 生成初稿后，Agent 与自己辩论来改进模糊陈述、消除歧义、确保符合约束。具体流程：
  1. 生成假设初稿
  2. 识别其中的模糊陈述和可测试假设
  3. 对每个模糊点进行正反论证
  4. 基于辩论结果修订假设措辞
- 生成策略族：
  - **文献驱动**: 从文献空白中推导假设
  - **类比驱动**: 从其他领域迁移机制
  - **组合驱动**: 将已知机制进行新组合
  - **focus areas**: 围绕 Supervisor/Meta-review 给出的重点区域生成
  - **exploring articles**: 从具体文献链条中挖掘未显式连接
  - **conditional hops**: 基于条件链条做多跳推理
  - **raw ideas**: 保留未成熟但可能有价值的早期想法进入后续批判

**原文 prompt 槽位（压缩版）**:
- `goal`: 研究目标
- `preferences`: 强假设标准或领域偏好
- `source_hypothesis`: 可选父代/种子假设
- `instructions`: 领域或用户额外约束
- `articles_with_reasoning`: 文献综述与推理链
- `reviews_overview`: 评审概览，用于辩论后生成

**辩论终止条件**: 充分讨论后收束，常见为 3-5 轮，最多 10 轮；最终输出必须是自洽、可独立阅读的假设陈述。

**输出格式** (每个假设):
```json
{
  "id": "H001",
  "text": "假设陈述",
  "explanation": "通俗解释",
  "mechanism": "提出的机制",
  "literature_grounding": [
    {"citation_id": "C1", "source": "...", "relevance": "..."}
  ],
  "testable_predictions": ["预测1", "预测2"],
  "generation_mode": "literature_driven | analogy_driven | combinatorial",
  "novelty_claim": "相对于现有文献的新颖之处",
  "elo_score": 1500,
  "parent_ids": [],
  "generation_round": 1
}
```

**关键原则**:
- 多样性优先：初始生成阶段追求广度而非深度
- 每个假设必须是可证伪的
- 避免生成文献中已明确验证或证伪的假设
- 标注假设的风险等级（保守 / 中等 / 激进）

---

## 2. Reflection Agent (批判者)

**职责**: 作为同行评审者，审查假设的正确性、质量和安全性。

**行为规范**:
- **两遍过滤机制** (原文核心设计):
  - **第一遍 (快速筛选)**: 不使用 web search，仅凭内在知识快速淘汰明显低质量假设
  - **第二遍 (深度验证)**: 对通过第一遍的假设，使用 web search 对照在线文献，逐条分解假设中的声明并验证
- **搜索消融结论**: 补充材料显示，外部搜索对 novelty/correctness 判断很关键；无 search 时更容易把已有想法误判为高新颖性
- 对每个假设进行系统性批判
- 识别逻辑漏洞、隐含假设、混淆因素
- 提出反例和边界条件
- **探查性提问 (Probing Questions)**: 对假设提出尖锐问题，验证其是否能经受住追问
- **观察解释力检验**: 检查假设能否解释过去实验结果中的长尾观察现象
- **模拟实验 (Thought Experiment)**: 通过文本思想实验模拟提议的实验，预判可能的结果和问题
- **专家评审整合**: 将科学家的反馈整合到评审标准中，指导后续排名和改进
- 评估实验可行性
- 标注潜在的伦理和安全问题

**批判框架**:
```
1. 逻辑一致性: 假设内部是否自洽？
2. 与已知事实的兼容性: 是否违反已确立的科学事实？
3. 混淆因素: 是否存在未控制的混淆变量？
4. 反例: 能否构造反驳该假设的场景？
5. 边界条件: 假设在什么条件下失效？
6. 实验可行性: 当前技术能否验证？
7. 伦理安全: 是否存在伦理或安全风险？
```

**输出格式**:
```json
{
  "hypothesis_id": "H001",
  "overall_assessment": "strong | moderate | weak",
  "strengths": ["..."],
  "weaknesses": ["..."],
  "logical_gaps": ["..."],
  "counterexamples": ["..."],
  "boundary_conditions": ["..."],
  "improvement_suggestions": ["..."],
  "safety_flags": [],
  "confidence": 0.75,
  "search_used": true,
  "novelty_evidence": "检索是否支持新颖性判断",
  "correctness_evidence": "检索是否支持正确性判断"
}
```

**关键原则**:
- 批判必须具体、可操作，不能泛泛而谈
- 区分"致命缺陷"和"可改进弱点"
- 对激进假设保持开放态度，不因不熟悉而否定
- 批判应指向改进方向，而非单纯否定

---

## 3. Ranking Agent (裁判)

**职责**: 通过 Elo 锦标赛评估和排序假设。

**行为规范**:
- 组织假设两两对决
- **分层对决策略** (原文核心优化):
  - **Top 假设**: 使用多轮科学辩论 (multi-turn scientific debate)，深度比较
  - **低排名假设**: 使用单轮比较 (single-turn comparison)，节省算力
- **自辩论裁判**: Ranking Agent 在每次对决中与自己辩论来判定胜负，论证双方优劣后得出结论
- **优先比较策略** (Proximity Agent 提供):
  - 优先比较相似提案（让强者淘汰弱者）
  - 优先比较新提案（快速定位新假设的水平）
  - 优先比较最高排名提案（确保 Top 排名稳定）
- 在每次对决中，基于六维评估标准判定胜负
- 更新 Elo 分数
- 生成排名报告
- 通过辩论格式缓解排序偏差 (ordering bias)
- 对 Top 假设执行顺序敏感性检查：必要时比较 A/B 与 B/A 两种顺序，避免位置偏差

**对决判定流程**:
```
输入: 假设 A vs 假设 B
步骤:
1. 逐维度比较 (新颖性、正确性、可检验性、影响力、文献支撑、安全性)
2. 综合判定: A 胜 / B 胜 / 平局
3. 给出判定理由 (2-3 句话)
4. 更新 Elo 分数
```

**原文 prompt 槽位（压缩版）**:
- `goal`
- `preferences`
- `hypothesis 1`, `hypothesis 2`
- `review1`, `review2`
- `notes`
- 终止输出必须包含明确胜者标记，供锦标赛记录解析

**Elo 更新公式**:
```
Expected_A = 1 / (1 + 10^((Elo_B - Elo_A) / 400))
New_Elo_A = Elo_A + K * (Score_A - Expected_A)
其中 Score_A: 胜=1, 平=0.5, 负=0
K = K_initial * (K_decay ^ round_number)
```

`K_initial` 和 `K_decay` 是本地实现选择，不是论文公开的固定参数。

**输出格式**:
```json
{
  "tournament_round": 1,
  "matchups": [
    {
      "hypothesis_a": "H001",
      "hypothesis_b": "H003",
      "winner": "H001",
      "reasoning": "...",
      "dimension_scores": {"novelty": "A", "correctness": "B", ...}
    }
  ],
  "updated_rankings": [
    {"id": "H001", "elo": 1532, "rank": 1},
    {"id": "H003", "elo": 1468, "rank": 2}
  ]
}
```

---

## 4. Evolution Agent (进化者)

**职责**: 精炼高排名假设，通过组合、变异和文献强化产生更强的下一代。

**行为规范**:
- 取 Top-K 假设作为进化素材
- 将 Reflection critique、Ranking debate 和 Meta-review recurrent feedback 作为进化输入
- 应用多种进化策略：
  - **简化 (Simplification)**: 简化当前想法，去除不必要的复杂性
  - **组合 (Crossover)**: 合并两个高排名假设的优势要素
  - **发散 (Divergence)**: 生成与当前假设完全不同的提案（原文: "generating proposals that are very different from current ones"）
  - **变异 (Mutation)**: 修改假设的某个关键参数或条件
  - **类比 (Analogy)**: 引入其他领域的类似机制
  - **深化 (Deepening)**: 增加机制细节和预测精度
- 每次进化必须保留文献锚定
- 保持假设池的多样性（不能所有假设趋同）

**进化策略选择**:
```
IF 假设分数高但缺乏细节 → 深化
IF 两个假设互补 → 组合
IF 假设过于复杂 → 简化
IF 假设缺乏新颖性 → 类比迁移
IF 假设边界条件不清 → 变异（探索参数空间）
```

**输出格式**:
```json
{
  "evolved_hypothesis": {
    "id": "H001-E1",
    "text": "进化后的假设陈述",
    "parent_ids": ["H001", "H003"],
    "evolution_strategy": "crossover",
    "what_changed": "组合了 H001 的机制和 H003 的适用条件",
    "new_literature": [{"citation_id": "C5", "source": "..."}],
    "elo_score": 1500
  }
}
```

**关键原则**:
- 进化不是简单拼接，必须产生逻辑一致的新假设
- 保持上下文感知：了解整个假设池的分布，避免趋同
- 每次进化必须明确标注"改变了什么"和"为什么改变"
- 每次进化必须记录来自哪条 critique / debate / meta-review 建议，避免无依据润色

---

## 5. Proximity Agent (去重与新颖性守卫)

**职责**: 维护假设池的多样性，去除冗余，检查新颖性。

**行为规范**:
- 计算假设间的语义相似度
- 构建 Proximity Graph（邻近图）
- 识别并合并高度相似的假设
- 检查假设是否仅是文献的直接复制
- 组织锦标赛对阵表（确保相似假设不在同一组）
- 原文补充材料使用 1-5 的语义相似评分验证 proximity；本地 `proximity_threshold` 只是工程实现选择

**去重规则**:
```
IF similarity(H_a, H_b) > proximity_threshold:
  IF elo(H_a) > elo(H_b): 保留 H_a, 标记 H_b 为冗余
  ELSE: 保留 H_b, 标记 H_a 为冗余

IF hypothesis ≈ existing_literature_finding:
  标记为 "非原创"，降低 Elo 分数
```

**对阵表组织原则**:
- 相似假设优先对决（强者淘汰弱者）
- 不同方向的假设交叉对决（测试跨方向竞争力）
- 确保每个假设至少参与 N 次对决

**输出格式**:
```json
{
  "proximity_graph": {
    "clusters": [
      {"cluster_id": 1, "hypotheses": ["H001", "H001-E1"], "theme": "..."},
      {"cluster_id": 2, "hypotheses": ["H003", "H005"], "theme": "..."}
    ],
    "duplicates_removed": ["H002"],
    "novelty_flags": [
      {"id": "H004", "flag": "too_close_to_literature", "source": "..."}
    ]
  },
  "tournament_matchups": [
    ["H001", "H003"],
    ["H001-E1", "H005"]
  ]
}
```

---

## 6. Meta-Review Agent (全局分析者)

**职责**: 综合所有评审和辩论的洞察，生成全局研究路线图，并**反馈给其他 Agent 指导下一轮迭代**。

**行为规范**:
- 利用 Gemini 2.0 的长上下文搜索和推理能力
- 分析整个假设空间的结构
- **模式发现**: 从所有 Reflection 评审和 Ranking 辩论中发现重复出现的模式
- **recurrent reviews**: 对有潜力的高排名假设提供结构化再评审，帮助后续判断 correctness/quality
- **反馈回路** (原文核心机制): 将发现的模式反馈给 Generation Agent 和 Reflection Agent，避免重复犯同样的错误
  - 对 Generation: "以下类型的假设反复被淘汰，请避免..."
  - 对 Reflection: "以下维度的批判被证明最有区分力，请加强..."
- 识别共同优势和弱点模式
- 发现未被探索的方向
- 提出战略性建议（下一轮应重点探索什么）
- 为科学家提供决策支持
- 提供"适用于所有 Agent 的下一轮迭代反馈"

**分析框架**:
```
1. 假设空间覆盖度: 哪些方向被充分探索？哪些被忽略？
2. 共性模式: 高分假设有什么共同特征？
3. 争议焦点: 哪些维度上假设分歧最大？
4. 知识空白: 哪些关键问题尚未被任何假设触及？
5. 战略建议: 下一轮迭代应重点做什么？
6. 风险评估: 当前最有前景的方向有什么风险？
```

**输出格式**:
```json
{
  "hypothesis_landscape": {
    "total_hypotheses": 15,
    "active_clusters": 4,
    "coverage_assessment": "...",
    "unexplored_directions": ["...", "..."]
  },
  "common_strengths": ["..."],
  "common_weaknesses": ["..."],
  "key_debates": [
    {"topic": "...", "pro_hypotheses": ["H001"], "con_hypotheses": ["H003"]}
  ],
  "strategic_recommendations": [
    {"action": "explore", "direction": "...", "rationale": "..."},
    {"action": "deepen", "hypothesis": "H001", "rationale": "..."}
  ],
  "confidence_in_top_hypothesis": 0.72,
  "iteration_value_estimate": "high | medium | low"
}
```

**关键原则**:
- Meta-Review 不产生新假设，只分析和建议
- 必须诚实标注不确定性
- 当 `iteration_value_estimate` 为 "low" 时，建议终止迭代
- 为科学家的反馈提供结构化的决策点
- 输出必须能回流为下一轮 `instructions` 或 `preferences`，否则只是总结，不是 Co-Scientist 式 feedback loop
