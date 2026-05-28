# 完整工作流程

## Phase 0: SCOPE — 研究目标解析

**执行者**: Supervisor

**输入**: 用户的自然语言研究目标

**步骤**:
1. 解析研究目标，提取核心科学问题
2. 识别领域 → **加载 `domains/{domain_id}.yaml` 配置文件**
3. 分解为 2-5 个子问题
4. 确定配置参数（假设数量、迭代轮次等）
5. 如有种子想法，整合到初始方向中
6. 将领域配置中的覆盖项（评估维度、进化策略、文献源等）注入到各 Agent 的行为参数中
7. 执行安全筛查：拒绝或降级 dangerous / dual-use / unethical research goals

**领域配置加载**:
- 如果 `domains/{domain}.yaml` 存在 → 加载并覆盖默认行为
- 如果不存在 → 使用引擎默认配置（通用模式）
- 用户可在交互中动态调整领域配置的任何参数

**输出**: 工作流配置 JSON，包含来源边界和本地实现参数声明

**与用户交互**: 使用 AskUserQuestion 确认：
- 研究目标理解是否正确
- 期望的锤炼深度（快速/标准/深度）
- 是否有特定约束或偏好

---

## Phase 1: GENERATE — 初始假设池生成

**执行者**: Generation Agent

**步骤**:
1. **文献检索**: 使用 WebSearch 检索 5-15 篇核心文献
2. **知识综合**: 提取关键发现、空白和争议
3. **假设生成**: 使用多策略生成初始假设池
   - 文献驱动: 从知识空白推导
   - 类比驱动: 跨领域迁移
   - 组合驱动: 已知机制新组合
   - focus areas / exploring articles / conditional hops / raw ideas: 见 `agent-roles.md`
4. **初始标注**: 为每个假设标注风险等级和新颖性声明

**多样性保障**:
- 确保假设覆盖至少 3 个不同方向
- 包含保守、中等、激进三种风险等级
- 避免所有假设都基于同一篇文献

**输出**: 假设池 (10-30 个假设，每个含完整元数据)

---

## Phase 2: REFLECT — 系统性批判

**执行者**: Reflection Agent

**步骤**:
1. 对每个假设执行快速筛查，淘汰明显低质量或不安全假设
2. 对保留假设执行检索增强审查，重点核验 novelty 和 correctness
3. 对每个假设执行七维批判框架
4. 标注致命缺陷 vs 可改进弱点
5. 为每个假设生成改进建议
6. 标记需要额外文献支撑的假设

**批判深度控制**:
- 快速模式: 每个假设 3-5 句批判
- 标准模式: 每个假设完整七维分析
- 深度模式: 每个假设 + 交叉批判（假设 A 的成立是否影响假设 B）

**输出**: 每个假设的批判报告

---

## Phase 3: RANK — Elo 锦标赛

**执行者**: Ranking Agent + Proximity Agent

**步骤**:
1. **Proximity Agent** 构建对阵表
   - 计算假设间相似度
   - 组织对阵：相似假设优先对决 + 跨方向交叉对决
   - 确保每个假设至少参与 `tournament_rounds × 2` 次对决
2. **Ranking Agent** 执行对决
   - 逐对比较，六维评估
   - 判定胜负，更新 Elo
   - 记录判定理由
3. **排名稳定性检查**
   - 如果 Top-5 排名在最后 N 次对决中未变化，提前终止
   - 否则继续对决直到达到预设轮数

**Elo 初始化**: 所有假设起始 Elo = 1500

**输出**: 排名表 + 对决记录

---

## Phase 4: EVOLVE — 假设进化

**执行者**: Evolution Agent

**步骤**:
1. 取 Top-K 假设作为进化素材
2. 结合 Reflection Agent 的改进建议、Ranking debate 记录和 Meta-review recurrent feedback
3. 对每个 Top-K 假设应用最适合的进化策略
4. 补充新文献支撑
5. 生成进化后的假设（标注父代和变化点）

**进化数量**: 每轮产生 `top_k_evolve` 个进化假设

**多样性约束**: Evolution Agent 必须了解整个假设池分布，避免所有进化假设趋向同一方向

**输出**: 进化后的假设集合

---

## Phase 5: PROXIMITY — 去重与新颖性检查

**执行者**: Proximity Agent

**步骤**:
1. 将进化后的假设加入假设池
2. 重新计算全池相似度矩阵
3. 去除冗余假设（相似度 > threshold）
4. 检查新颖性（是否仅是文献复制）
5. 更新 Proximity Graph

**输出**: 清洗后的假设池 + Proximity Graph

---

## Phase 6: META-REVIEW — 全局分析

**执行者**: Meta-Review Agent

**步骤**:
1. 分析当前假设空间结构
2. 识别共性模式和争议焦点
3. 评估未探索方向
4. 生成战略建议
5. 评估继续迭代的价值

**终止条件判断**:
- 如果 `iteration_value_estimate` = "low"，建议终止
- 如果 Top-3 假设 Elo 分数趋于稳定（变化 < 5%），建议终止
- 如果已达 `max_iterations`，强制终止

**输出**: 全局分析报告 + 战略建议

---

## Phase 7: FEEDBACK — 科学家反馈

**执行者**: Supervisor (与用户交互)

**呈现内容**:
```markdown
## 第 N 轮迭代结果

### Top-5 假设
1. [H001] Elo: 1632 — 假设陈述...
2. [H003-E1] Elo: 1598 — 假设陈述...
...

### 假设空间洞察
- 主要方向: ...
- 未探索方向: ...
- 关键争议: ...

### Meta-Review 建议
- 下一轮重点: ...
- 建议终止? 否 / 是 (原因: ...)
```

**反馈选项** (使用 AskUserQuestion):
1. 继续迭代（当前方向）
2. 调整方向（提供新约束或偏好）
3. 深入某个特定假设
4. 注入新的种子想法
5. 终止并输出最终报告

**反馈整合**:
- 用户确认的方向 → 增加该方向的生成权重
- 用户否定的方向 → 降低相关假设 Elo
- 用户注入的新想法 → 作为下一轮 Generation 的种子
- 用户的约束 → 更新 Reflection 的批判标准

---

## Phase 8: ITERATE — 迭代循环

**条件**: 用户选择继续迭代

**步骤**:
1. 整合用户反馈到配置中
2. 重新进入 Phase 1（Generation Agent 基于当前假设池和反馈生成新假设）
3. 新假设与存活假设一起进入 Phase 2-6
4. Elo 分数累积（不重置；如 domain profile 要重置，必须在报告中声明）
5. 进化谱系持续记录

**迭代间的变化**:
- K 值衰减：后期对决对 Elo 影响更小（排名趋于稳定）
- 生成策略调整：基于 Meta-Review 的建议调整生成模式比例
- 批判深度递增：后期 Reflection 更严格

---

## Phase 9: PACKAGE — 最终输出

**执行者**: Supervisor + Meta-Review Agent

**步骤**:
1. 生成最终假设排名
2. 为 Top-N 假设生成详细报告
3. 绘制假设进化谱系
4. 生成实验验证建议
5. 输出完整报告

**输出**: 使用 [hypothesis-report.md](../templates/hypothesis-report.md) 模板

---

## 异步执行模型

本 skill 模拟 Co-Scientist 的异步任务框架：

```
Supervisor 维护一个 Worker Queue:
- 任务可以并行执行（如多个假设的 Reflection 可并行）
- 任务有依赖关系（Ranking 依赖 Reflection 完成）
- 资源动态分配（如果某方向假设质量低，减少该方向的生成）
```

在 Claude Code 环境中的实现：
- 使用 Agent tool 并行执行独立的子任务
- 使用 JSON 文件持久化假设状态
- 使用 AskUserQuestion 实现 scientist-in-the-loop
- 使用 WebSearch 实现文献锚定
