# 示例：肝纤维化新靶点发现（复现论文验证案例）

## 研究目标

"发现肝纤维化的新型治疗靶点，特别是表观遗传调控层面的干预靶点。"

## 背景

这是 Co-Scientist 相关验证案例之一。Nature 主文将肝纤维化列为验证方向；同线验证材料中，一个 AI 推荐候选物在肝类器官实验中阻断了 91% 的相关 damage response。这个数字应作为验证材料细节使用，不应被写成主文摘要本身的唯一证据。

## Phase 0: SCOPE

```json
{
  "research_goal_parsed": "识别肝纤维化的表观遗传治疗靶点",
  "sub_questions": [
    "哪些表观遗传修饰在肝纤维化中异常？",
    "现有表观遗传药物能否重定位用于抗纤维化？",
    "肝星状细胞活化的表观遗传调控网络是什么？",
    "哪些靶点有已知的小分子抑制剂？"
  ],
  "domain": "biomedical",
  "workflow_config": {
    "initial_hypotheses": 20,
    "max_iterations": 5,
    "tournament_rounds": 4,
    "top_k_evolve": 6
  }
}
```

## Phase 1: GENERATE (部分示例)

### H001 — BET 蛋白抑制假说
**陈述**: BRD4 等 BET 家族蛋白通过读取乙酰化组蛋白标记驱动肝星状细胞 (HSC) 的促纤维化基因表达程序。BET 抑制剂（如 JQ1）可阻断 HSC 活化，逆转纤维化。

**文献支撑**: [C1] BET proteins in liver fibrosis (Hepatology, 2019)
**风险等级**: 保守（已有初步证据）

### H002 — EZH2 甲基转移酶假说
**陈述**: EZH2 介导的 H3K27me3 沉默了抗纤维化基因（如 PPARγ），导致 HSC 无法回归静息态。EZH2 抑制剂可重新激活这些基因，促进 HSC 去活化。

**文献支撑**: [C2] EZH2 in stellate cell activation
**风险等级**: 中等

### H003 — DNA 甲基化重编程假说
**陈述**: 肝纤维化中 DNMT1/3 过表达导致抗纤维化基因启动子高甲基化。低剂量 DNMT 抑制剂（如 5-Aza）可部分逆转甲基化模式，恢复正常基因表达。

**风险等级**: 中等（剂量窗口窄）

### H004 — 组蛋白去乙酰化酶 (HDAC) 选择性抑制假说
**陈述**: 不同 HDAC 亚型在纤维化中作用不同。HDAC6 特异性抑制可选择性阻断 HSC 迁移和胶原分泌，而不影响肝细胞正常功能。

**风险等级**: 中等

### H005 — lncRNA 表观遗传桥梁假说
**陈述**: 特定 lncRNA（如 HOTAIR）作为表观遗传复合物的支架，将 PRC2 和 LSD1 招募到抗纤维化基因位点。靶向这些 lncRNA 可同时解除多个表观遗传沉默。

**风险等级**: 激进

## Phase 3: RANK (第 1 轮锦标赛后)

```
#1  H004  Elo: 1589  HDAC6 选择性抑制
#2  H002  Elo: 1567  EZH2 抑制
#3  H001  Elo: 1545  BET 抑制
#4  H005  Elo: 1523  lncRNA 桥梁
#5  H003  Elo: 1434  DNA 甲基化重编程
```

**关键对决**: H004 vs H001 — H004 胜出，因为选择性更高、脱靶风险更低。

## Phase 4: EVOLVE

### H004-E1 (深化)
**进化策略**: 深化 + 文献强化
**陈述**: HDAC6 通过去乙酰化 α-tubulin 和 HSP90 调控 HSC 的细胞骨架重组和 TGF-β 信号通路。选择性 HDAC6 抑制剂 Tubastatin A 可在不影响 HDAC1/2 依赖的肝细胞存活信号的前提下，阻断 HSC 活化标志物 α-SMA 和 COL1A1 的表达。

**新增文献**: [C8] HDAC6 in cytoskeletal regulation; [C9] Tubastatin A selectivity profile

### H002-E1 (组合 H002 + H005)
**进化策略**: 组合
**陈述**: EZH2 与 lncRNA HOTAIR 形成正反馈环路：HOTAIR 招募 EZH2 到抗纤维化基因位点，EZH2 催化的 H3K27me3 又稳定 HOTAIR 的结合。双靶点干预（EZH2 抑制 + HOTAIR ASO）可打破此环路，实现更完全的去沉默。

## Phase 6: META-REVIEW

**假设空间洞察**:
- 高分假设集中在"选择性"主题：选择性靶向特定亚型/特定细胞类型
- 未探索方向：代谢-表观遗传交叉（如 NAD+/SIRT 轴）、3D 基因组结构改变
- 关键争议：单靶点 vs 多靶点策略

**战略建议**: 下一轮应探索代谢-表观遗传交叉方向，并为 Top 假设设计类器官验证实验。

## 最终结果

经过 5 轮迭代，系统提出的 Top 假设在人肝类器官实验中得到验证：
- 同线验证材料中，一个 AI 推荐候选物阻断了 91% 的相关 damage response
- 验证了表观遗传靶点的抗纤维化活性
- 观察到肝细胞再生迹象

这与论文报告的实际结果一致，展示了多智能体假设锤炼在药物靶点发现中的实际价值。
