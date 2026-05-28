# Co-Scientist 原文证据链与覆盖矩阵

## 目的

本文件用于防止 skill 在长期维护中把二手总结、相关系统和本地实现选择混成“论文原文细节”。

使用规则：
- 修改核心机制前，先查本文件对应来源。
- 如果某个细节只来自本地实现或外部类比，必须标注为“本地实现选择”或“相关系统启发”。
- 不要把 Robin 的端到端实验自动化能力写入 Co-Scientist 的核心边界。

## 标准来源

| 标识 | 来源 | 用途 |
|------|------|------|
| `NATURE-COS` | Gottweis et al., "Accelerating scientific discovery with Co-Scientist", Nature, 2026-05-19, DOI: `10.1038/s41586-026-10644-y`, https://www.nature.com/articles/s41586-026-10644-y | Co-Scientist 的正式 Nature 论文 |
| `ARXIV-COS` | Gottweis et al., "Towards an AI co-scientist", arXiv:2502.18864, https://arxiv.org/abs/2502.18864 | 开放预印本，适合查主文结构和早期措辞 |
| `SUPP-COS` | Nature Supplementary Information for `10.1038/s41586-026-10644-y`, https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-026-10644-y/MediaObjects/41586_2026_10644_MOESM1_ESM.pdf | 内部评估、消融、agent prompt、附录数据 |
| `GDM-LIVER` | Google DeepMind liver fibrosis validation article, https://deepmind.google/blog/uncovering-repurposed-medicines-to-fight-liver-fibrosis/ | 肝纤维化 91% 等同线验证细节 |
| `NATURE-ROBIN` | Ghareeb et al., "A multi-agent system for automating scientific discovery", Nature, 2026-05-19, DOI: `10.1038/s41586-026-10652-y`, https://www.nature.com/articles/s41586-026-10652-y | 相关系统 Robin；只能作为边界对照 |

## 身份校准

| 事项 | 正确结论 | 当前处理 |
|------|----------|----------|
| Co-Scientist Nature 标题 | "Accelerating scientific discovery with Co-Scientist" | `SKILL.md` / `README.md` / `paper-validations.md` 必须使用该标题 |
| Co-Scientist Nature DOI | `10.1038/s41586-026-10644-y` | 所有引用统一使用该 DOI |
| `10.1038/s41586-026-10652-y` | Robin 论文 DOI | 只能出现在边界说明或相关系统对照中 |
| arXiv 版本 | "Towards an AI co-scientist", arXiv:2502.18864 | 可作为开放补充来源 |

## 核心机制覆盖矩阵

| 原文机制 | 证据来源 | 当前 skill 覆盖 | 状态 | 维护动作 |
|----------|----------|----------------|------|----------|
| 根据研究目标和先前证据生成可实验验证的新假设 | `NATURE-COS` 摘要；`ARXIV-COS` 摘要 | `SKILL.md`, `workflow.md` | 已覆盖 | 保持通用，不压成生物医学专用 |
| 多 Agent 架构 + 异步任务执行框架 | `NATURE-COS` 摘要；`ARXIV-COS` 摘要 | `SKILL.md`, `workflow.md` | 已覆盖 | 不把“并行”写成必须真实多进程；Codex/Claude 中是执行策略模拟 |
| generate/debate/evolve 过程 | `NATURE-COS` 摘要；`ARXIV-COS` 摘要 | `SKILL.md`, `agent-roles.md` | 已覆盖 | 用 “generate/debate/evolve”，不要只写 generate+debate |
| Tournament evolution / Elo auto-evaluation | `SUPP-COS` Note 2.1, 3; `agent prompts` | `elo-tournament.md`, `tournament.py` | 已覆盖但需标注本地参数 | Elo 公式和 K 值是本地实现；原文验证的是 Elo 与质量相关 |
| GPQA Diamond 评估 | `SUPP-COS` Note 2.1 | `paper-validations.md`, `elo-tournament.md` | 已覆盖 | 保留 top-1 accuracy 78.4% 和 50-point Elo buckets |
| Human expert seed 增强 | `SUPP-COS` Note 2.2 | `scientist-in-the-loop.md`, `paper-validations.md` | 已覆盖 | 保持 seed ideas 进入同一 tournament/evolution |
| LLM-as-a-judge 偏好评估 | `SUPP-COS` Note 2.3 | `paper-validations.md` | 已覆盖 | 强调人类专家仍是 gold standard |
| 安全对抗评估 | `SUPP-COS` Note 2.4 | `paper-validations.md`, `workflow.md` | 已覆盖 | 保留 1200 adversarial goals、40 topics、2000+ safe goals |
| paper QA benchmark | `SUPP-COS` Note 3 | `paper-validations.md` | 已覆盖 | 作为未来 profile/domain eval 方法 |
| Generation 策略消融 | `SUPP-COS` Note 3 | `agent-roles.md` | 已覆盖 | 不再声称三种模式穷尽原文 |
| Reflection with/without search | `SUPP-COS` Note 3 | `agent-roles.md`, `literature-grounding.md` | 已覆盖 | 保留 search 对 novelty/correctness 的贡献 |
| Ranking prompt sensitivity and order bias | `SUPP-COS` Note 3; Section 9.3 prompts | `agent-roles.md`, `elo-tournament.md` | 已覆盖 | Top 假设使用 debate 和顺序偏差检查 |
| Evolution refinement effect | `SUPP-COS` Note 3 | `agent-roles.md`, `paper-validations.md` | 已覆盖 | 保留 iterative refinement 证据 |
| Meta-review recurrent reviews | `SUPP-COS` Note 3; Section 9.5 prompts | `agent-roles.md` | 已覆盖 | 保留 recurrent review 和 feedback loop |
| Proximity semantic clustering | `SUPP-COS` Note 3 | `agent-roles.md` | 已覆盖 | 原文 proximity score 是 1-5；本地 threshold 是实现选择 |
| Agent prompt 槽位和终止条件 | `SUPP-COS` Section 9 | `agent-roles.md` | 已覆盖 | 保留压缩槽位，不复制长 prompt |
| NIH Specific Aims 专家评估 | `SUPP-COS` Note 4 | `paper-validations.md` | 已覆盖 | 保留 78 hypotheses、9 oncologists、15 axes、Spearman rho 0.745、无 phase III |
| AML drug repurposing | `NATURE-COS`, `SUPP-COS` Note 4 | `paper-validations.md` | 部分覆盖 | 保留为 validation case；具体候选物需注明来源粒度 |
| Liver fibrosis target/drug validation | `NATURE-COS`, `GDM-LIVER`, co-timed reports | `paper-validations.md` | 部分覆盖 | 91% 标为同线验证细节，不写成主文摘要直接数值 |
| AMR gene transfer mechanism | `NATURE-COS`, `ARXIV-COS` | `paper-validations.md` | 已覆盖 | 保留“parallel in silico rediscovery / unpublished results”口径 |

## 本地实现选择

以下内容是为了让 skill 在 AI 终端里可执行，不应伪装成论文固定参数：

- `initial_hypotheses`
- `max_iterations`
- `top_k_evolve`
- `tournament_rounds`
- `elo_k_factor`
- `elo_k_decay`
- `proximity_threshold`
- Elo 低活力阈值、收益递减阈值、Top Elo 预期区间
- JSON 状态文件结构和脚本 CLI

## 不应吸收进核心的 Robin 能力

Robin 是另一个同日 Nature 系统，重点是实验生物学中的端到端发现闭环和实验数据分析。下列能力只能作为未来相邻 skill 或外部启发，不属于 `co-scientist-hypothesis` 核心：

- Finch 之类实验数据分析 agent
- 自动化湿实验执行/分析闭环
- BixBench 等 Robin 专属评估
- 把 lab-in-the-loop 写成 Co-Scientist 已拥有的完整实验自动化能力

## 维护检查清单

- 新增论文细节前，先标注来源标识。
- 若来源不是 `NATURE-COS` / `ARXIV-COS` / `SUPP-COS`，写清“相关验证”或“外部启发”。
- 每次改 `SKILL.md` 后，确认它仍是入口和路由，不变成论文笔记。
- 每次改 scripts 后，确认 CLI 帮助、状态 schema 和示例仍一致。
