#!/usr/bin/env python3
"""
Co-Scientist Report Generator

从假设状态文件生成最终报告。
基于 templates/hypothesis-report.md 模板填充实际数据。

用法:
  python scripts/generate_report.py --top-n 5 --format markdown
  python scripts/generate_report.py --top-n 3 --format json
  python scripts/generate_report.py --lineage  # 生成进化谱系图
"""

import json
import sys
import os
from datetime import datetime
from pathlib import Path

STATE_DIR = ".co-scientist"
STATE_FILE = f"{STATE_DIR}/state.json"


def load_state():
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_hypothesis(hid: str) -> dict:
    filepath = f"{STATE_DIR}/hypotheses/{hid}.json"
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"id": hid, "text": "(详情未找到)", "elo_score": 1500}


def generate_lineage_tree(state: dict) -> str:
    """生成 ASCII 进化谱系图。"""
    lines = ["```"]
    lines.append("进化谱系图")
    lines.append("═" * 50)

    # 收集所有假设的父子关系
    all_ids = (state["hypothesis_pool"]["active"] +
               state["hypothesis_pool"]["eliminated"] +
               state["hypothesis_pool"]["dormant"])

    # 找到根节点（无父代的假设）
    roots = []
    children_map = {}  # parent_id -> [child_ids]

    for hid in all_ids:
        h = load_hypothesis(hid)
        parents = h.get("lineage", {}).get("parent_ids", [])
        if not parents:
            roots.append(hid)
        else:
            for pid in parents:
                if pid not in children_map:
                    children_map[pid] = []
                children_map[pid].append(hid)

    # 递归打印树
    def print_tree(node_id, prefix="", is_last=True):
        h = load_hypothesis(node_id)
        elo = h.get("current_elo", h.get("elo_score", 1500))
        status = h.get("status", "active")
        status_icon = {"active": "●", "eliminated": "✗", "dormant": "○"}.get(status, "?")

        connector = "└── " if is_last else "├── "
        lines.append(f"{prefix}{connector}{status_icon} {node_id} (Elo: {elo})")

        children = children_map.get(node_id, [])
        for i, child in enumerate(children):
            child_prefix = prefix + ("    " if is_last else "│   ")
            print_tree(child, child_prefix, i == len(children) - 1)

    for i, root in enumerate(sorted(roots)):
        if i > 0:
            lines.append("")
        print_tree(root, "", i == len(roots) - 1)

    lines.append("```")
    return "\n".join(lines)


def generate_elo_chart(state: dict) -> str:
    """生成 ASCII Elo 演化图。"""
    history = state.get("iteration_history", [])
    if not history:
        return "(无迭代历史数据)"

    lines = ["```"]
    lines.append("Elo 分数演化")
    lines.append("═" * 50)

    # 简化的 ASCII 图表
    max_elo = max(h.get("top_elo", 1500) for h in history)
    min_elo = min(h.get("avg_elo", 1500) for h in history) if history else 1500

    for entry in history:
        iteration = entry.get("iteration", "?")
        top_elo = entry.get("top_elo", 1500)
        avg_elo = entry.get("avg_elo", 1500)

        # 归一化到 0-40 的宽度
        range_elo = max(max_elo - min_elo, 1)
        top_bar = int((top_elo - min_elo) / range_elo * 40)
        avg_bar = int((avg_elo - min_elo) / range_elo * 40)

        lines.append(f"  Iter {iteration}: Top {'█' * top_bar} {top_elo}")
        lines.append(f"          Avg {'░' * avg_bar} {avg_elo}")
        lines.append("")

    lines.append("```")
    return "\n".join(lines)


def generate_markdown_report(top_n: int = 5):
    """生成 Markdown 格式的最终报告。"""
    state = load_state()
    rankings = state.get("elo_rankings", [])

    report = []
    report.append(f"# {state['research_goal']} — 假设锤炼报告\n")
    report.append(f"**生成日期**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    report.append(f"**迭代轮次**: {state['current_iteration']}")
    report.append(f"**活跃假设**: {len(state['hypothesis_pool']['active'])} / 初始生成 {state['config']['initial_hypotheses']}")
    if rankings:
        report.append(f"**最高 Elo**: {rankings[0]['elo']}")
    report.append("")

    # 方法概述
    report.append("## 1. 方法概述\n")
    report.append("本报告采用 Co-Scientist 式多智能体假设锤炼方法（Gottweis et al., Nature, 2026），")
    report.append(f"通过 {state['current_iteration']} 轮迭代的生成-辩论-进化循环完成假设筛选。\n")
    report.append("> 方法边界：Elo、阈值、状态 schema 和脚本流程是本 skill 的本地实现选择，用于复现 Co-Scientist 的核心思想，不等同于论文公开的内部系统参数。\n")

    config = state["config"]
    report.append("| 参数 | 值 |")
    report.append("|------|-----|")
    report.append(f"| 初始假设数 | {config['initial_hypotheses']} |")
    report.append(f"| 迭代轮次 | {state['current_iteration']} |")
    report.append(f"| 锦标赛轮数/迭代 | {config['tournament_rounds']} |")
    report.append(f"| Top-K 进化 | {config['top_k_evolve']} |")
    report.append(f"| 最终 K 值 | {config['elo_k_factor'] * config['elo_k_decay'] ** state['current_iteration']:.1f} |")
    report.append("")

    # Top-N 假设
    report.append(f"## 2. Top-{top_n} 假设\n")

    for i, ranked in enumerate(rankings[:top_n], 1):
        h = load_hypothesis(ranked["id"])
        report.append(f"### #{i}: {ranked['id']} (Elo: {ranked['elo']})\n")
        report.append(f"**陈述**: {h.get('text', '(未找到)')}\n")
        report.append(f"**机制**: {h.get('mechanism', '(未提供)')}\n")
        report.append(f"**通俗解释**: {h.get('explanation', '(未提供)')}\n")

        # 文献
        grounding = h.get("literature_grounding", [])
        if grounding:
            report.append("**文献支撑**:")
            for cite in grounding:
                cid = cite.get("citation_id", "?")
                source = cite.get("source", cite.get("title", "未知"))
                report.append(f"- [{cid}] {source}")
            report.append("")

        # 预测
        predictions = h.get("testable_predictions", [])
        if predictions:
            report.append("**可检验预测**:")
            for j, pred in enumerate(predictions, 1):
                report.append(f"{j}. {pred}")
            report.append("")

        # 进化历史
        lineage = h.get("lineage", {})
        if lineage.get("parent_ids"):
            report.append(f"**进化自**: {', '.join(lineage['parent_ids'])} (策略: {lineage.get('evolution_strategy', '未知')})\n")

        report.append("---\n")

    # 进化谱系
    report.append("## 3. 进化谱系\n")
    report.append(generate_lineage_tree(state))
    report.append("")

    # Elo 演化
    report.append("## 4. Elo 分数演化\n")
    report.append(generate_elo_chart(state))
    report.append("")

    # 局限性
    report.append("## 5. 局限性\n")
    report.append("- Elo 分数反映假设间的相对质量，不是绝对正确性")
    report.append("- 依赖开放获取文献，可能遗漏关键未发表结果")
    report.append("- 假设锦标赛不替代实验验证")
    report.append("- 需要人类研究者做最终判断")
    report.append("")

    # 写入文件
    report_text = "\n".join(report)
    output_path = f"{STATE_DIR}/report/final-report.md"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(f"✓ 报告已生成: {output_path}")
    print(f"  Top-{top_n} 假设 | {state['current_iteration']} 轮迭代 | {len(rankings)} 个排名假设")
    return output_path


def generate_json_export(top_n: int = 5):
    """生成 JSON 格式的结构化输出。"""
    state = load_state()
    rankings = state.get("elo_rankings", [])

    export = {
        "research_goal": state["research_goal"],
        "domain": state["domain"],
        "iterations_completed": state["current_iteration"],
        "generated_at": datetime.now().isoformat(),
        "top_hypotheses": [],
        "full_rankings": rankings,
        "config": state["config"],
        "iteration_history": state.get("iteration_history", []),
    }

    for ranked in rankings[:top_n]:
        h = load_hypothesis(ranked["id"])
        export["top_hypotheses"].append(h)

    output_path = f"{STATE_DIR}/report/export.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(export, f, ensure_ascii=False, indent=2)

    print(f"✓ JSON 导出: {output_path}")
    return output_path


if __name__ == "__main__":
    top_n = 5
    fmt = "markdown"

    for i, arg in enumerate(sys.argv[1:], 1):
        if arg == "--top-n" and i + 1 < len(sys.argv):
            top_n = int(sys.argv[i + 1])
        elif arg == "--format" and i + 1 < len(sys.argv):
            fmt = sys.argv[i + 1]
        elif arg == "--lineage":
            state = load_state()
            print(generate_lineage_tree(state))
            sys.exit(0)

    if fmt == "markdown":
        generate_markdown_report(top_n)
    elif fmt == "json":
        generate_json_export(top_n)
    else:
        print(f"✗ 未知格式: {fmt}. 支持: markdown, json")
        sys.exit(1)
