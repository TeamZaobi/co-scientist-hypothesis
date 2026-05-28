#!/usr/bin/env python3
"""
Co-Scientist Hypothesis Validator

验证假设文件的完整性和质量。
基于原文 Reflection Agent 的评估维度，检查假设是否满足最低质量标准。

用法:
  python scripts/validate_hypothesis.py hypotheses/H001.json
  python scripts/validate_hypothesis.py --all
  python scripts/validate_hypothesis.py --check-novelty H001
"""

import json
import sys
import os
from pathlib import Path

STATE_DIR = ".co-scientist"

REQUIRED_FIELDS = [
    "id", "text", "explanation", "mechanism",
    "literature_grounding", "testable_predictions", "metadata"
]

METADATA_REQUIRED = [
    "generation_mode", "generation_round", "risk_level", "novelty_claim"
]

VALID_GENERATION_MODES = ["literature_driven", "analogy_driven", "combinatorial"]
VALID_RISK_LEVELS = ["conservative", "moderate", "aggressive"]
VALID_STATUSES = ["active", "eliminated", "dormant"]


def validate_hypothesis(filepath: str) -> tuple:
    """验证单个假设文件。返回 (is_valid, errors, warnings)。"""
    errors = []
    warnings = []

    if not os.path.exists(filepath):
        return False, [f"文件不存在: {filepath}"], []

    with open(filepath, "r", encoding="utf-8") as f:
        try:
            h = json.load(f)
        except json.JSONDecodeError as e:
            return False, [f"JSON 解析失败: {e}"], []

    # 必需字段检查
    for field in REQUIRED_FIELDS:
        if field not in h:
            errors.append(f"缺少必需字段: {field}")

    # 假设陈述质量
    text = h.get("text", "")
    if len(text) < 20:
        errors.append(f"假设陈述过短 ({len(text)} 字符)，需要更具体的描述")
    if len(text) > 2000:
        warnings.append(f"假设陈述过长 ({len(text)} 字符)，考虑精简")

    # 文献引用检查
    grounding = h.get("literature_grounding", [])
    if not grounding:
        errors.append("缺少文献引用 (literature_grounding 为空)")
    else:
        for i, cite in enumerate(grounding):
            if "citation_id" not in cite:
                errors.append(f"引用 {i} 缺少 citation_id")
            if "source" not in cite and "title" not in cite:
                warnings.append(f"引用 {cite.get('citation_id', i)} 缺少来源信息")

    # 可检验预测
    predictions = h.get("testable_predictions", [])
    if not predictions:
        errors.append("缺少可检验预测 (testable_predictions 为空)")
    elif len(predictions) < 2:
        warnings.append("建议至少提供 2 个可检验预测")

    # 元数据检查
    metadata = h.get("metadata", {})
    for field in METADATA_REQUIRED:
        if field not in metadata:
            warnings.append(f"元数据缺少: {field}")

    gen_mode = metadata.get("generation_mode", "")
    if gen_mode and gen_mode not in VALID_GENERATION_MODES:
        warnings.append(f"未知生成模式: {gen_mode}")

    risk = metadata.get("risk_level", "")
    if risk and risk not in VALID_RISK_LEVELS:
        warnings.append(f"未知风险等级: {risk}")

    # Elo 分数合理性
    elo = h.get("current_elo", h.get("elo_score"))
    if elo is not None:
        if elo < 1000 or elo > 2500:
            warnings.append(f"Elo 分数异常: {elo}")

    # 谱系检查
    lineage = h.get("lineage", {})
    if h.get("id", "").count("-E") > 0:  # 进化假设
        if not lineage.get("parent_ids"):
            errors.append("进化假设缺少 parent_ids")
        if not lineage.get("evolution_strategy"):
            warnings.append("进化假设未标注 evolution_strategy")

    # 新颖性声明
    novelty = metadata.get("novelty_claim", "")
    if not novelty:
        warnings.append("缺少新颖性声明 (novelty_claim)")
    elif len(novelty) < 10:
        warnings.append("新颖性声明过于简短")

    is_valid = len(errors) == 0
    return is_valid, errors, warnings


def validate_all():
    """验证所有假设文件。"""
    hyp_dir = f"{STATE_DIR}/hypotheses"
    if not os.path.exists(hyp_dir):
        print("✗ 假设目录不存在")
        sys.exit(1)

    files = sorted(Path(hyp_dir).glob("*.json"))
    if not files:
        print("✗ 未找到假设文件")
        sys.exit(1)

    total = len(files)
    valid_count = 0
    total_errors = 0
    total_warnings = 0

    print(f"═══ 假设质量验证 ({total} 个文件) ═══\n")

    for filepath in files:
        is_valid, errors, warnings = validate_hypothesis(str(filepath))
        status = "✓" if is_valid else "✗"
        total_errors += len(errors)
        total_warnings += len(warnings)
        if is_valid:
            valid_count += 1

        if errors or warnings:
            print(f"{status} {filepath.name}")
            for e in errors:
                print(f"    ERROR: {e}")
            for w in warnings:
                print(f"    WARN:  {w}")
        else:
            print(f"{status} {filepath.name}")

    print(f"\n{'─' * 50}")
    print(f"结果: {valid_count}/{total} 通过 | {total_errors} 错误 | {total_warnings} 警告")

    # 多样性检查
    if files:
        modes = set()
        risks = set()
        for filepath in files:
            with open(filepath, "r", encoding="utf-8") as f:
                h = json.load(f)
            modes.add(h.get("metadata", {}).get("generation_mode", "unknown"))
            risks.add(h.get("metadata", {}).get("risk_level", "unknown"))

        print(f"\n多样性:")
        print(f"  生成模式覆盖: {modes}")
        print(f"  风险等级覆盖: {risks}")
        if len(modes) < 2:
            print(f"  ⚠ 生成模式单一，建议增加多样性")
        if len(risks) < 2:
            print(f"  ⚠ 风险等级单一，建议包含不同风险水平的假设")

    return total_errors == 0


def check_novelty(hypothesis_id: str):
    """检查假设的新颖性（是否仅是文献复制）。"""
    filepath = f"{STATE_DIR}/hypotheses/{hypothesis_id}.json"
    if not os.path.exists(filepath):
        print(f"✗ 假设文件不存在: {filepath}")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        h = json.load(f)

    print(f"═══ 新颖性检查: {hypothesis_id} ═══\n")
    print(f"假设: {h.get('text', '')[:200]}...")
    print(f"\n新颖性声明: {h.get('metadata', {}).get('novelty_claim', '未提供')}")
    print(f"生成模式: {h.get('metadata', {}).get('generation_mode', '未知')}")

    grounding = h.get("literature_grounding", [])
    print(f"\n文献引用数: {len(grounding)}")

    # 新颖性层次判定提示
    print(f"\n─── 新颖性层次判定指南 ───")
    print(f"  完全原创: 文献中未见类似主张")
    print(f"  组合原创: 各要素已知，但组合方式新颖")
    print(f"  延伸原创: 基于已知结论的合理延伸")
    print(f"  非原创:   文献中已明确提出 → 应降低 Elo")
    print(f"  已证伪:   文献中已被实验否定 → 应淘汰")
    print(f"\n请 Proximity Agent 基于文献检索结果判定新颖性层次。")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python validate_hypothesis.py <filepath | --all | --check-novelty ID>")
        sys.exit(1)

    if sys.argv[1] == "--all":
        success = validate_all()
        sys.exit(0 if success else 1)
    elif sys.argv[1] == "--check-novelty":
        if len(sys.argv) < 3:
            print("✗ 必须提供假设 ID")
            sys.exit(1)
        check_novelty(sys.argv[2])
    else:
        is_valid, errors, warnings = validate_hypothesis(sys.argv[1])
        status = "✓ 验证通过" if is_valid else "✗ 验证失败"
        print(status)
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN:  {w}")
        sys.exit(0 if is_valid else 1)
