#!/usr/bin/env python3
"""
Co-Scientist Hypothesis State Manager

初始化、读取、验证假设锤炼会话状态。
供 Claude Code 在执行 skill 时调用，确保状态一致性。

用法:
  python scripts/state_manager.py init --goal "研究目标" --domain biomedical
  python scripts/state_manager.py status
  python scripts/state_manager.py validate
  python scripts/state_manager.py add-hypothesis --file hypotheses/H001.json
  python scripts/state_manager.py update-elo --id H001 --elo 1532
  python scripts/state_manager.py report --top-n 5
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

STATE_DIR = ".co-scientist"
STATE_FILE = f"{STATE_DIR}/state.json"

DEFAULT_CONFIG = {
    "initial_hypotheses": 15,
    "max_iterations": 4,
    "top_k_evolve": 5,
    "tournament_rounds": 3,
    "elo_k_factor": 32,
    "elo_k_decay": 0.8,
    "proximity_threshold": 0.85,
    "feedback_mode": "interactive",
}


def init(goal: str, domain: str = "general", config_overrides: dict = None):
    """初始化新的假设锤炼会话。"""
    os.makedirs(f"{STATE_DIR}/hypotheses", exist_ok=True)
    os.makedirs(f"{STATE_DIR}/tournaments", exist_ok=True)
    os.makedirs(f"{STATE_DIR}/meta-reviews", exist_ok=True)
    os.makedirs(f"{STATE_DIR}/feedback", exist_ok=True)
    os.makedirs(f"{STATE_DIR}/report", exist_ok=True)

    config = {**DEFAULT_CONFIG}
    if config_overrides:
        config.update(config_overrides)

    state = {
        "version": "1.0.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "research_goal": goal,
        "domain": domain,
        "config": config,
        "current_iteration": 0,
        "current_phase": "SCOPE",
        "hypothesis_pool": {"active": [], "eliminated": [], "dormant": []},
        "elo_rankings": [],
        "iteration_history": [],
        "meta_review_feedback": [],
        "termination_reason": None,
    }

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

    print(f"✓ 会话初始化完成: {STATE_DIR}/")
    print(f"  研究目标: {goal}")
    print(f"  领域: {domain}")
    print(f"  配置: {json.dumps(config, ensure_ascii=False)}")


def status():
    """显示当前会话状态。"""
    if not os.path.exists(STATE_FILE):
        print("✗ 未找到活跃会话。使用 'init' 创建新会话。")
        sys.exit(1)

    with open(STATE_FILE, "r", encoding="utf-8") as f:
        state = json.load(f)

    pool = state["hypothesis_pool"]
    print(f"═══ Co-Scientist 假设锤炼会话 ═══")
    print(f"研究目标: {state['research_goal']}")
    print(f"领域: {state['domain']}")
    print(f"当前迭代: {state['current_iteration']}")
    print(f"当前阶段: {state['current_phase']}")
    print(f"假设池: {len(pool['active'])} 活跃 / {len(pool['eliminated'])} 淘汰 / {len(pool['dormant'])} 休眠")

    if state["elo_rankings"]:
        print(f"\nTop-5 排名:")
        for i, h in enumerate(state["elo_rankings"][:5], 1):
            print(f"  #{i} [{h['id']}] Elo: {h['elo']}")

    if state["termination_reason"]:
        print(f"\n终止原因: {state['termination_reason']}")


def validate():
    """验证状态一致性。"""
    if not os.path.exists(STATE_FILE):
        print("✗ 未找到状态文件")
        sys.exit(1)

    with open(STATE_FILE, "r", encoding="utf-8") as f:
        state = json.load(f)

    errors = []
    warnings = []

    # 检查必需字段
    required = ["version", "research_goal", "domain", "config", "current_iteration",
                "current_phase", "hypothesis_pool", "elo_rankings"]
    for field in required:
        if field not in state:
            errors.append(f"缺少必需字段: {field}")

    # 检查假设文件与池的一致性
    pool = state.get("hypothesis_pool", {})
    all_ids = pool.get("active", []) + pool.get("eliminated", []) + pool.get("dormant", [])
    for hid in all_ids:
        hfile = f"{STATE_DIR}/hypotheses/{hid}.json"
        if not os.path.exists(hfile):
            errors.append(f"假设文件缺失: {hfile}")

    # 检查 Elo 排名与活跃池的一致性
    ranked_ids = {h["id"] for h in state.get("elo_rankings", [])}
    active_ids = set(pool.get("active", []))
    if ranked_ids != active_ids:
        missing_rank = active_ids - ranked_ids
        extra_rank = ranked_ids - active_ids
        if missing_rank:
            warnings.append(f"活跃假设未在排名中: {missing_rank}")
        if extra_rank:
            warnings.append(f"排名中包含非活跃假设: {extra_rank}")

    # 检查 Elo 分数合理性
    for h in state.get("elo_rankings", []):
        if h["elo"] < 1000 or h["elo"] > 2500:
            warnings.append(f"Elo 分数异常: {h['id']} = {h['elo']}")

    # 检查迭代历史连续性
    history = state.get("iteration_history", [])
    for i, entry in enumerate(history):
        if entry.get("iteration") != i + 1:
            errors.append(f"迭代历史不连续: 期望 {i+1}, 实际 {entry.get('iteration')}")

    # 输出结果
    if errors:
        print(f"✗ 验证失败 ({len(errors)} 错误, {len(warnings)} 警告)")
        for e in errors:
            print(f"  ERROR: {e}")
    else:
        print(f"✓ 验证通过 ({len(warnings)} 警告)")

    for w in warnings:
        print(f"  WARN: {w}")

    return len(errors) == 0


def update_phase(phase: str):
    """更新当前阶段。"""
    valid_phases = ["SCOPE", "GENERATE", "REFLECT", "RANK", "EVOLVE",
                    "PROXIMITY", "META-REVIEW", "FEEDBACK", "ITERATE", "PACKAGE"]
    if phase not in valid_phases:
        print(f"✗ 无效阶段: {phase}. 有效值: {valid_phases}")
        sys.exit(1)

    with open(STATE_FILE, "r", encoding="utf-8") as f:
        state = json.load(f)

    state["current_phase"] = phase
    state["updated_at"] = datetime.now(timezone.utc).isoformat()

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

    print(f"✓ 阶段更新为: {phase}")


def compute_elo_update(elo_a: float, elo_b: float, result: float, k: float) -> tuple:
    """计算 Elo 更新。result: 1.0=A胜, 0.5=平, 0.0=A负"""
    expected_a = 1.0 / (1.0 + 10 ** ((elo_b - elo_a) / 400))
    expected_b = 1.0 - expected_a
    new_a = elo_a + k * (result - expected_a)
    new_b = elo_b + k * ((1 - result) - expected_b)
    return round(new_a), round(new_b)


def diminishing_returns_check(window: int = 3) -> bool:
    """检测收益递减。"""
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        state = json.load(f)

    history = state.get("iteration_history", [])
    if len(history) < window + 1:
        return False

    recent_gains = []
    for i in range(-window, 0):
        if "top_elo" in history[i] and "top_elo" in history[i - 1]:
            gain = history[i]["top_elo"] - history[i - 1]["top_elo"]
            recent_gains.append(gain)

    if not recent_gains:
        return False

    avg_gain = sum(recent_gains) / len(recent_gains)
    is_diminishing = avg_gain < 10

    if is_diminishing:
        print(f"⚠ 收益递减检测: 最近 {window} 轮平均 Elo 增益 = {avg_gain:.1f} (< 10)")
        print(f"  建议: 考虑终止迭代或注入新方向")
    else:
        print(f"✓ 仍有改善空间: 最近 {window} 轮平均 Elo 增益 = {avg_gain:.1f}")

    return is_diminishing


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python state_manager.py <command> [options]")
        print("命令: init, status, validate, update-phase, elo-calc, diminishing-check")
        sys.exit(1)
    if sys.argv[1] in ("-h", "--help"):
        print("用法: python state_manager.py <command> [options]")
        print("命令: init, status, validate, update-phase, elo-calc, diminishing-check")
        sys.exit(0)

    cmd = sys.argv[1]

    if cmd == "init":
        goal = ""
        domain = "general"
        for i, arg in enumerate(sys.argv[2:], 2):
            if arg == "--goal" and i + 1 < len(sys.argv):
                goal = sys.argv[i + 1]
            elif arg == "--domain" and i + 1 < len(sys.argv):
                domain = sys.argv[i + 1]
        if not goal:
            print("✗ 必须提供 --goal 参数")
            sys.exit(1)
        init(goal, domain)

    elif cmd == "status":
        status()

    elif cmd == "validate":
        success = validate()
        sys.exit(0 if success else 1)

    elif cmd == "update-phase":
        if len(sys.argv) < 3:
            print("✗ 必须提供阶段名称")
            sys.exit(1)
        update_phase(sys.argv[2])

    elif cmd == "elo-calc":
        if len(sys.argv) < 6:
            print("用法: elo-calc <elo_a> <elo_b> <result> <k>")
            sys.exit(1)
        new_a, new_b = compute_elo_update(
            float(sys.argv[2]), float(sys.argv[3]),
            float(sys.argv[4]), float(sys.argv[5])
        )
        print(f"A: {sys.argv[2]} → {new_a} | B: {sys.argv[3]} → {new_b}")

    elif cmd == "diminishing-check":
        diminishing_returns_check()

    else:
        print(f"✗ 未知命令: {cmd}")
        sys.exit(1)
