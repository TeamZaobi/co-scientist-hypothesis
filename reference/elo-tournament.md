# Elo 锦标赛机制详解

## 来源

Co-Scientist 使用 Elo 锦标赛作为假设质量的自动评估指标。补充材料验证了 Elo 与 GPQA Diamond 准确率之间的正相关性：Elo 分数越高，平均正确率越高；每个问题选择最高 Elo 输出时，top-1 accuracy 为 78.4%。

## 核心原理

Elo 评分系统源自国际象棋，核心思想是：通过两两对决的胜负结果，推断参与者的相对实力。

### 为什么用 Elo 而非直接打分

| 方法 | 问题 |
|------|------|
| 绝对打分 (1-10) | 标准漂移、不同假设间不可比 |
| 投票排名 | 无法处理大量假设、计算复杂 |
| Elo 锦标赛 | 相对比较更稳定、可扩展、自校准 |

## 实现细节

### 初始化

```
所有假设初始 Elo = 1500
K_initial = 32 (标准国际象棋 K 值)
K_decay = 0.8 (每轮衰减)
```

以上 `1500 / 32 / 0.8` 是本 skill 的工程实现选择，用来获得可解释、可复现的本地评分流程；不要把它们写成论文固定参数。

### 对决流程

```python
def run_matchup(hypothesis_a, hypothesis_b, ranking_agent):
    """
    Ranking Agent 作为裁判，比较两个假设。
    """
    judgment = ranking_agent.compare(
        hypothesis_a,
        hypothesis_b,
        criteria=[
            "novelty",      # 新颖性
            "correctness",  # 正确性
            "testability",  # 可检验性
            "impact",       # 影响力
            "grounding",    # 文献支撑
            "safety"        # 安全性
        ]
    )
    
    # judgment.winner: "A" | "B" | "draw"
    # judgment.reasoning: 判定理由
    # judgment.dimension_breakdown: 各维度胜负
    
    return judgment
```

### Elo 更新

```python
def update_elo(elo_a, elo_b, result, k_factor):
    """
    result: 1.0 (A胜), 0.5 (平局), 0.0 (A负)
    """
    expected_a = 1.0 / (1.0 + 10 ** ((elo_b - elo_a) / 400))
    expected_b = 1.0 - expected_a
    
    new_elo_a = elo_a + k_factor * (result - expected_a)
    new_elo_b = elo_b + k_factor * ((1 - result) - expected_b)
    
    return new_elo_a, new_elo_b
```

### K 值衰减

```python
def get_k_factor(round_number, k_initial=32, k_decay=0.8):
    """
    后期对决对 Elo 影响更小，排名趋于稳定。
    """
    return k_initial * (k_decay ** round_number)
```

## 对阵表组织 (Proximity Agent 负责)

### 原则

1. **相似假设优先对决**: 相似度高的假设先对决，让强者淘汰弱者
2. **跨方向交叉对决**: 不同方向的假设也要对决，测试跨方向竞争力
3. **最少对决保障**: 每个假设至少参与 `2 × tournament_rounds` 次对决
4. **避免重复对决**: 同一对假设在同一轮中不重复对决

### 对阵表生成算法

```python
def generate_matchups(hypotheses, proximity_graph, tournament_round):
    matchups = []
    
    # Phase 1: 相似假设对决 (50% 的对决)
    for cluster in proximity_graph.clusters:
        pairs = all_pairs(cluster.hypotheses)
        matchups.extend(sample(pairs, len(pairs) // 2))
    
    # Phase 2: 跨方向对决 (50% 的对决)
    cross_pairs = cross_cluster_pairs(proximity_graph.clusters)
    matchups.extend(sample(cross_pairs, len(matchups)))
    
    # Phase 3: 补充对决 (确保最少参与次数)
    underrepresented = [h for h in hypotheses 
                        if count_matchups(h, matchups) < 2 * tournament_round]
    for h in underrepresented:
        opponent = random_choice([x for x in hypotheses if x != h])
        matchups.append((h, opponent))
    
    return matchups
```

## 锦标赛轮次

### 单轮锦标赛

一轮锦标赛包含所有预定对决的执行和 Elo 更新。

### 多轮锦标赛

`tournament_rounds` 参数控制每次 Phase 3 (RANK) 中执行的锦标赛轮数：
- 1 轮: 快速排序，适合初始筛选
- 3 轮: 标准深度，排名较稳定 [默认]
- 5+ 轮: 深度排序，排名高度稳定

### 提前终止

如果连续 N 次对决后 Top-5 排名未变化，提前终止当前轮次。

## 排名稳定性指标

```python
def ranking_stability(elo_history, window=10):
    """
    计算最近 window 次对决中 Top-5 排名的变化次数。
    stability = 1 - (changes / window)
    """
    recent = elo_history[-window:]
    changes = sum(1 for i in range(1, len(recent)) 
                  if top_5(recent[i]) != top_5(recent[i-1]))
    return 1.0 - (changes / window)
```

## Elo 与假设质量的关系

论文验证：
- Elo 分数与 GPQA Diamond Set 准确率正相关
- 使用 50-point Elo buckets 做分桶分析
- 每个 GPQA 问题使用 Gemini 2.0 生成 32 个参考响应，控制问题难度分布偏差
- 每题选择最高 Elo 输出时，Co-Scientist top-1 accuracy 为 78.4%
- 随着 test-time compute 增加，平均 Elo 和最高 Elo 均持续上升
- Elo 是相对排序信号，不是实验验证或绝对正确性证明

## 在本 Skill 中的应用

### 呈现给用户的信息

每轮迭代后，向用户展示：
```
假设排名 (第 N 轮, K=25.6)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#1  [H001-E2]  Elo: 1687  ▲+45  "假设陈述..."
#2  [H003-E1]  Elo: 1634  ▲+12  "假设陈述..."
#3  [H007]     Elo: 1589  ▼-8   "假设陈述..."
#4  [H001]     Elo: 1556  ▼-32  "假设陈述..."
#5  [H012-E1]  Elo: 1543  ▲+23  "假设陈述..."
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
排名稳定性: 0.85 | 活跃假设: 12 | 已淘汰: 8
```

### 淘汰机制

- Elo 低于 1350 的假设标记为"低活力"
- 连续 3 轮 Elo 下降的假设标记为"衰退"
- 被标记的假设不参与下一轮进化，但保留在池中（可能被后续进化重新激活）

上述淘汰阈值是本地实现选择；领域 profile 可以调整，但必须在报告中披露。
