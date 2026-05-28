# 文献锚定与 Web Search 策略

## 原则

Co-Scientist 的核心优势之一是综合先前开放文献并据此形成假设。在本 skill 中，文献锚定默认通过 WebSearch 实现；如果 `domains/{domain}.yaml` 指定 PubMed、Semantic Scholar、arXiv 等领域源，应优先使用领域源。

补充材料的 Reflection 消融显示，外部搜索对 novelty 和 correctness 判断很关键；因此，高排名假设必须记录检索依据，而不能只依赖模型内在知识。

## 检索策略

### Phase 1 (Generation) 的文献检索

**目标**: 建立研究领域的知识基线，识别空白和争议。

**检索层次**:
1. **核心检索** (必做): 研究目标的直接关键词
2. **扩展检索** (推荐): 相关机制、方法、模型
3. **跨领域检索** (可选): 类比领域的相关工作

**检索模板**:
```
核心: "{research_goal} review" OR "{research_goal} mechanism"
扩展: "{key_mechanism} {target_system}" 
跨领域: "{analogous_mechanism} {different_domain}"
```

**每轮检索量**: 5-15 篇文献（根据领域复杂度调整）

### Phase 4 (Evolution) 的文献补充

**目标**: 为进化后的假设寻找新的支撑证据。

**策略**: 针对进化后假设的新增要素进行定向检索。

### 文献质量评估

| 来源类型 | 可信度 | 使用方式 |
|---------|--------|---------|
| Nature/Science/Cell 等顶刊 | 高 | 核心支撑 |
| 领域专业期刊 | 中-高 | 主要支撑 |
| 预印本 (arXiv/bioRxiv) | 中 | 补充证据，标注未经同行评审 |
| 综述文章 | 中 | 背景知识，不作为直接证据 |
| 新闻报道/博客 | 低 | 仅用于发现线索，不作为引用 |

## 引用格式

### 假设内引用

```
[C1] Author et al., "Title", Journal, Year. — 与假设的关联说明
[C2] Author et al., "Title", Journal, Year. — 与假设的关联说明
```

### 引用元数据

```json
{
  "citation_id": "C1",
  "title": "论文标题",
  "authors": "第一作者 et al.",
  "year": 2024,
  "journal": "期刊名",
  "url": "DOI 或 URL",
  "relevance": "支撑假设的哪个方面",
  "credibility": "high | medium | low",
  "peer_reviewed": true
}
```

## 新颖性检查 (Proximity Agent)

### 判定标准

一个假设被标记为"非原创"如果：
1. 其核心主张已在某篇文献中明确提出
2. 其机制描述与某篇文献的结论高度重合
3. 仅是将已知结论换了表述方式

### 新颖性层次

| 层次 | 定义 | 处理 |
|------|------|------|
| 完全原创 | 文献中未见类似主张 | 保留，高新颖性分 |
| 组合原创 | 各要素已知，但组合方式新颖 | 保留，中新颖性分 |
| 延伸原创 | 基于已知结论的合理延伸 | 保留，低新颖性分 |
| 非原创 | 文献中已明确提出 | 降低 Elo，标记 |
| 已证伪 | 文献中已被实验否定 | 淘汰 |

## 文献局限性声明

每份报告必须包含以下声明：
- 检索范围（哪些数据库/搜索引擎）
- 时间范围（检索截止日期）
- 语言限制（是否仅检索英文文献）
- 开放获取限制（付费文献可能被遗漏）
- 未发表结果（负面结果、在审稿件等无法获取）

## 与 MCP 服务器的集成（可选）

如果用户环境中配置了学术文献 MCP 服务器（如 PubMed、Semantic Scholar），优先使用：
- PubMed MCP: 生物医学领域
- Semantic Scholar MCP: 计算机科学领域
- arXiv MCP: 预印本检索

无 MCP 时，退回到 WebSearch 作为默认检索工具。
