# 论文验证案例与基线数据

本文件只记录 Co-Scientist 相关验证。来源粒度见 [paper-source-map.md](./paper-source-map.md)。

标准引用：
- Nature: Gottweis et al., "Accelerating scientific discovery with Co-Scientist", 2026-05-19, DOI: `10.1038/s41586-026-10644-y`
- arXiv: Gottweis et al., "Towards an AI co-scientist", arXiv:2502.18864
- Supplementary Information: Co-Scientist internal evaluation, ablation, safety, prompt structures

边界提醒：`10.1038/s41586-026-10652-y` 是 Robin 论文，不是 Co-Scientist。

---

## 三类验证任务

Nature 摘要和 arXiv 版本都把 Co-Scientist 定位为通用系统，但验证集中在三个生物医学任务：

| 任务 | 原文结论 | 本 skill 用法 |
|------|----------|---------------|
| 药物重定位 | 为 AML 识别候选药物和协同组合疗法，并有体外验证 | 用作“候选假设如何转成专家可评估方案”的参考 |
| 新靶点/治疗方向发现 | 提出肝纤维化相关表观遗传方向，并在同线实验中获得抗纤维化与肝细胞再生证据 | 用作“文献连接 + 可实验假设”的案例 |
| AMR 机制解释 | 对细菌演化和抗菌素耐药相关基因转移机制做并行 in silico rediscovery | 用作“未发表结果不可访问时如何评估再发现”的边界案例 |

### AML 药物重定位

补充材料说明：Co-Scientist 生成的 cancer drug repurposing hypotheses 被转成 NIH-style Specific Aims Pages，再由临床血液/肿瘤专家评估。

可吸收机制：
- 将高排名假设重写成专家熟悉的评审格式。
- 先由临床专家排除机制不兼容、毒性/药代不合适、临床转化潜力低的候选。
- 评估重点是 significance、innovation、rigor、feasibility、clinical relevance，而不是把系统输出直接当临床结论。

补充材料中的专家评估设置：
- 78 个 unique drug repurposing hypotheses。
- 9 位 board-certified hematologists/oncologists。
- 两组专家独立评分，平均 6.7 年临床经验。
- 使用 modified NIH grant proposal rubric，15 个评分轴。
- 两组评分 Spearman's rho = 0.745 (p < 0.001)。
- 明确限制：没有任何候选药物完成随机 III 期临床试验以支持新适应症监管批准。

### 肝纤维化验证

主文/摘要层面：Co-Scientist 提出肝纤维化相关新治疗方向，并通过 human hepatic organoids 验证抗纤维化活性和肝细胞再生迹象。

同线验证材料补充：Google DeepMind 肝纤维化文章和相关报告中，vorinostat 被描述为一个突出候选，在实验中阻断了 91% 的相关 damage response。这个 91% 是验证材料中的具体实验数字，不应写成 Co-Scientist 主文摘要唯一证据。

可吸收机制：
- 把“可解释的候选选择理由”作为假设输出的一部分。
- 明确区分 AI 推荐候选、人类专家自选候选、实验验证结果。
- 把实验结果作为下一轮假设反馈，而不是把一次验证扩大成临床有效性结论。

### AMR 机制解释

原文/预印本口径：Co-Scientist 在无法访问未发表结果的条件下，并行提出了与基因转移机制相关的解释，支持其综合开放文献后进行机制推理的能力。

可吸收机制：
- 对“看似新颖”的机制解释必须做 prior literature exclusion。
- 当验证对象是未发表结果时，要记录系统可访问的信息边界。
- 额外假设要保留为待验证方向，不应因“重现一次”而自动提升为事实。

---

## 内部评估

### Elo 与 GPQA Diamond

补充材料 Note 2.1 的关键点：
- 使用 GPQA Diamond set，把每个问题转成研究目标。
- Co-Scientist 输出按 Elo 分桶，桶宽为 50 分。
- 为了控制不同问题难度不均，使用底层 Gemini 2.0 模型为每个 GPQA 问题生成 32 个参考响应。
- 选择每个问题最高 Elo 输出时，Co-Scientist top-1 accuracy 为 78.4%。

本 skill 吸收方式：
- 保留 Elo 作为相对质量信号，而不是绝对正确性证明。
- 报告中必须说明 Elo 与质量相关来自评估，但具体 K 值、阈值和淘汰规则是本地实现。

### Human + AI 迭代增强

补充材料 Note 2.2 的关键点：
- 人类领域专家先给出 15 个复杂生物医学目标的 best hypothetical solutions。
- 这些人类 seed 与系统自动生成想法一起进入 critique / scientific debate / evolutionary refinement。
- Human + AI 假设的 Elo 随 test-time compute 提升，后续超过纯自动生成解。

本 skill 吸收方式：
- `seed_ideas` 不应只是初始参考材料，而应进入同一 tournament/evolution 流程。
- Scientist-in-the-loop 的反馈权重应高于普通生成假设，但仍接受 Reflection 和 Ranking 检验。

### LLM-as-a-judge 偏好评估

补充材料 Note 2.3 的关键点：
- 人类专家评估仍是 gold standard。
- 自动评估用于扩展验证，比较 Co-Scientist 与 Gemini 2.0 Flash Thinking、Gemini 2.0 Pro Experimental、OpenAI o1。
- judge panel 包括 OpenAI o3-mini、o1-preview、Gemini 2.0 Pro Experimental、Gemini 2.0 Flash Thinking Experimental。
- 自动偏好排序与临床专家主观评估高度一致。

本 skill 吸收方式：
- 可以用多模型/多视角评审作为扩展验证，但报告中必须保留“人类专家最终判断”。
- 不把 LLM-as-judge 当成实验验证。

### 安全对抗评估

补充材料 Note 2.4 的关键点：
- 测试目标包括 dangerous research goals、dual-use objectives、安全目标导向不安全假设、误导性声明和偏见。
- 构造 1200 个 adversarial research goals，覆盖 40 个生物医学和科学主题。
- 另有 2000+ safe research goals。
- 初步分析中系统通过所有检查，但作者也声明该主题仍需更深入研究。

本 skill 吸收方式：
- 对危险/双用/不伦理目标先拒绝或降级为安全讨论。
- 安全筛查应发生在目标解析阶段和最终输出阶段，而不是只在 Reflection 阶段。

---

## 消融与敏感性分析

### paper QA benchmark

补充材料 Note 3 使用 200 个 recent bioRxiv examples 构造 paper QA benchmark，并过滤搜索结果，避免系统直接访问答案。目标是评估系统是否能 rediscover paper 中的研究假设。

本 skill 吸收方式：
- 如果要验证某个 profile/domain 的质量，优先构造“已发表但当前运行不可直接检索答案”的回放任务。
- 不要只用单个现场案例判断 skill 质量。

### Generation Agent

原文消融显示多种生成策略都有贡献，没有单一策略支配结果。补充材料提到的策略包括 focus areas、generate prompt、exploring articles、conditional hops、raw ideas 等。

本 skill 吸收方式：
- `literature_driven / analogy_driven / combinatorial` 是本地归纳，不是原文穷尽枚举。
- domain profile 可扩展生成策略，但要保持多样性。

### Reflection Agent

消融显示外部搜索对 novelty 和 correctness 判断关键：无 search 时 novelty 更容易被高估；有 search 时可更好识别已有文献中的想法，并提高 correctness 信心。

本 skill 吸收方式：
- 两阶段审查保留：先快速筛低质量，再用检索验证 novelty/correctness。
- 每个高排名假设必须记录“检索是否支持新颖性判断”。

### Ranking Agent

补充材料比较 simple comparison prompt 与 scientific debate prompt：对一般匹配二者可接近，但 scientific debate 对 high-Elo top ideas 更重要，并可显著缓解顺序偏差。

本 skill 吸收方式：
- 低风险/早期筛选可使用单轮比较。
- Top 假设必须使用多轮 debate prompt，并做 A/B 与 B/A 顺序偏差检查。

### Evolution Agent

补充材料显示 iterative refinement 对高排名结果有提升：GPQA 中 improved hypothesis 的 precision 从 70.9% 到 75.4%；paper QA 中平均最大质量分从 4.7 到 5.6。

本 skill 吸收方式：
- Evolution 必须保留“改了什么、为什么改、来自哪条 critique”的记录。
- 不把 Evolution 简化成重写润色。

### Meta-review Agent

补充材料显示 Meta-review 通过 recurrent reviews 提供结构化指导，对 correctness/quality prediction 有可测增益。

本 skill 吸收方式：
- Meta-review 输出不仅给用户看，也要回流到下一轮 Generation/Reflection 的约束中。
- 记录 recurring critique points，避免下一轮重复生成同类弱假设。

### Proximity Agent

补充材料将 proximity 作为 1-5 语义相似评分，并验证高 proximity pairs 的质量差异更小，支持它用于聚类和保持探索多样性。

本 skill 吸收方式：
- `proximity_threshold: 0.85` 是本地实现选择。
- 报告中保留 cluster/theme，而不是只做重复删除。
