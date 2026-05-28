# Test-Time Compute Scaling 与迭代策略

## 核心原理

Co-Scientist 论文的关键发现之一：增加 test-time compute 能持续改善假设质量。原文机制不是单纯“多生成几条”，而是更多 generate / critique / debate / evolve / meta-review 循环共同推动质量提升。

这与 LLM 领域的 test-time compute scaling 趋势一致：在推理阶段投入更多计算，可以持续改善输出质量。

## 在本 Skill 中的实现

### 计算预算与质量的关系

以下模式是本 skill 的本地执行档位，不是论文给出的固定参数或保证值。

```
快速模式 (1-2 轮):
├── 假设生成: 10-15 个
├── 锦标赛: 1 轮 (每假设 ~4 次对决)
├── 进化: 1 次
├── 目标: 快速获得可比较的候选方向
└── 适用: 初步探索、方向确认

标准模式 (3-5 轮) [默认]:
├── 假设生成: 15-25 个 (含进化后)
├── 锦标赛: 3 轮/迭代 × 3-5 迭代
├── 进化: 3-5 次
├── 目标: 获得较稳定的 Top 假设与主要反驳点
└── 适用: 正式研究、论文准备

深度模式 (6-10 轮):
├── 假设生成: 30-50 个 (含进化后)
├── 锦标赛: 4 轮/迭代 × 6-10 迭代
├── 进化: 6-10 次
├── 目标: 对关键方向做更充分的 debate/evolve/meta-review
└── 适用: 关键决策、高风险研究方向
```

### 收益递减检测

随着迭代增加，改善速度会递减。Meta-Review Agent 负责检测：

```python
def diminishing_returns(elo_history, window=3):
    """
    检测最近 window 轮的 Elo 改善是否低于阈值。
    """
    if len(elo_history) < window + 1:
        return False
    
    recent_gains = []
    for i in range(-window, 0):
        gain = elo_history[i]["top_elo"] - elo_history[i-1]["top_elo"]
        recent_gains.append(gain)
    
    avg_gain = sum(recent_gains) / len(recent_gains)
    
    # 本地实现选择：如果平均增益 < 10 Elo 点，建议终止
    return avg_gain < 10
```

### 自适应迭代

不是固定执行 `max_iterations` 轮，而是根据以下信号动态决定：

| 信号 | 含义 | 动作 |
|------|------|------|
| Top Elo 持续上升 (>15/轮，本地阈值) | 仍有改善空间 | 继续 |
| Top Elo 趋于平稳 (<10/轮，本地阈值) | 收益递减 | 建议终止 |
| 排名稳定性 > 0.9 (本地阈值) | 排名已收敛 | 建议终止 |
| 用户注入新方向 | 新的探索空间 | 重置衰减，继续 |
| 达到 max_iterations | 硬性上限 | 强制终止 |

## 并行化策略

在 Claude Code 环境中，通过 Agent tool 实现有限并行：

### 可并行的操作
- 多个假设的 Reflection（互相独立）
- 多个对决的 Ranking（互相独立）
- 文献检索（多个方向并行）

### 必须串行的操作
- Generation → Reflection（依赖生成结果）
- Ranking → Evolution（依赖排名结果）
- Evolution → Proximity（依赖进化结果）
- Meta-Review → Feedback（依赖全局分析）

### 实际执行模式

```
迭代 N:
├── [并行] Generation: 生成 5 个新假设
│   ├── Agent 1: 文献驱动生成
│   ├── Agent 2: 类比驱动生成
│   └── Agent 3: 组合驱动生成
├── [串行] 合并生成结果
├── [并行] Reflection: 批判所有新假设
│   ├── Agent 1: 批判 H_new_1, H_new_2
│   └── Agent 2: 批判 H_new_3, H_new_4, H_new_5
├── [串行] 合并批判结果
├── [并行] Ranking: 执行锦标赛对决
│   ├── Agent 1: 对决组 1
│   └── Agent 2: 对决组 2
├── [串行] 合并 Elo 更新
├── [串行] Evolution: 进化 Top-K
├── [串行] Proximity: 去重
├── [串行] Meta-Review: 全局分析
└── [串行] Feedback: 呈现给用户
```

## 成本透明度

每轮迭代的"计算成本"在本 skill 中体现为：
- LLM 调用次数（每次对决 = 1 次调用）
- WebSearch 调用次数
- 总 token 消耗估算
- 用户等待时间

报告中必须包含这些信息，让用户了解"更多迭代"的实际代价。
