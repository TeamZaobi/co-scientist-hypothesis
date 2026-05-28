#!/usr/bin/env python3
"""
Co-Scientist Tournament Runner

执行 Elo 锦标赛的对阵表生成和分数更新。
基于原文的分层对决策略：Top 假设多轮辩论，低排名假设单轮比较。

用法:
  python scripts/tournament.py generate-matchups --state .co-scientist/state.json
  python scripts/tournament.py record-result --match "H001,H003" --winner H001 --reasoning "..."
  python scripts/tournament.py summary
"""

import json
import sys
import os
import random
from datetime import datetime, timezone
from pathlib import Path
from itertools import combinations

STATE_DIR = ".co-scientist"
STATE_FILE = f"{STATE_DIR}/state.json"


def print_usage():
    print("用法: python tournament.py <command>")
    print("命令: generate-matchups, record-result, summary")


def load_state():
    if not os.path.exists(STATE_FILE):
        print("✗ 未找到活跃会话。使用 'python scripts/state_manager.py init --goal \"...\"' 创建新会话。")
        sys.exit(1)
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(state):
    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def get_k_factor(state):
    """根据当前迭代计算 K 值（衰减）。"""
    config = state["config"]
    k_initial = config["elo_k_factor"]
    k_decay = config["elo_k_decay"]
    iteration = state["current_iteration"]
    return k_initial * (k_decay ** iteration)


def compute_elo(elo_a, elo_b, result, k):
    """Elo 更新。result: 1.0=A胜, 0.5=平, 0.0=A负"""
    expected_a = 1.0 / (1.0 + 10 ** ((elo_b - elo_a) / 400))
    new_a = elo_a + k * (result - expected_a)
    new_b = elo_b + k * ((1 - result) - (1 - expected_a))
    return round(new_a), round(new_b)


def generate_matchups():
    """
    生成对阵表。基于原文的优先比较策略：
    1. 优先比较相似提案（Proximity Agent 提供）
    2. 优先比较新提案（快速定位水平）
    3. 优先比较最高排名提案（确保 Top 稳定）
    """
    state = load_state()
    active = state["hypothesis_pool"]["active"]
    rankings = {h["id"]: h["elo"] for h in state["elo_rankings"]}
    config = state["config"]
    tournament_rounds = config["tournament_rounds"]

    if len(active) < 2:
        print("✗ 活跃假设不足 2 个，无法组织锦标赛")
        sys.exit(1)

    # 按 Elo 排序
    sorted_active = sorted(active, key=lambda x: rankings.get(x, 1500), reverse=True)
    top_tier = sorted_active[:5]  # Top-5 用多轮辩论
    rest = sorted_active[5:]      # 其余用单轮比较

    matchups = []

    # 策略 1: Top 假设之间的对决（多轮辩论）
    top_pairs = list(combinations(top_tier, 2))
    for pair in top_pairs:
        matchups.append({
            "hypothesis_a": pair[0],
            "hypothesis_b": pair[1],
            "debate_type": "multi-turn",
            "priority": "high"
        })

    # 策略 2: 新假设 vs Top 假设（快速定位）
    # 识别新假设（本轮新生成的）
    new_hypotheses = [h for h in active if h not in [r["id"] for r in state.get("iteration_history", [{}])[-1].get("previous_active", [])]] if state.get("iteration_history") else active
    for new_h in new_hypotheses[:5]:
        if new_h not in top_tier:
            opponent = random.choice(top_tier) if top_tier else random.choice(active)
            if new_h != opponent:
                matchups.append({
                    "hypothesis_a": new_h,
                    "hypothesis_b": opponent,
                    "debate_type": "single-turn",
                    "priority": "medium"
                })

    # 策略 3: 低排名假设之间的对决（单轮）
    if len(rest) >= 2:
        rest_pairs = list(combinations(rest, 2))
        sampled = random.sample(rest_pairs, min(len(rest_pairs), tournament_rounds * 2))
        for pair in sampled:
            matchups.append({
                "hypothesis_a": pair[0],
                "hypothesis_b": pair[1],
                "debate_type": "single-turn",
                "priority": "low"
            })

    # 确保每个假设至少参与 2 次对决
    participation = {}
    for m in matchups:
        participation[m["hypothesis_a"]] = participation.get(m["hypothesis_a"], 0) + 1
        participation[m["hypothesis_b"]] = participation.get(m["hypothesis_b"], 0) + 1

    for h in active:
        if participation.get(h, 0) < 2:
            opponents = [x for x in active if x != h]
            if opponents:
                opponent = random.choice(opponents)
                matchups.append({
                    "hypothesis_a": h,
                    "hypothesis_b": opponent,
                    "debate_type": "single-turn",
                    "priority": "low"
                })

    # 去重
    seen = set()
    unique_matchups = []
    for m in matchups:
        key = tuple(sorted([m["hypothesis_a"], m["hypothesis_b"]]))
        if key not in seen:
            seen.add(key)
            unique_matchups.append(m)

    print(f"═══ 锦标赛对阵表 (第 {state['current_iteration']} 轮) ═══")
    print(f"K 值: {get_k_factor(state):.1f}")
    print(f"总对决数: {len(unique_matchups)}")
    print(f"  多轮辩论: {sum(1 for m in unique_matchups if m['debate_type'] == 'multi-turn')}")
    print(f"  单轮比较: {sum(1 for m in unique_matchups if m['debate_type'] == 'single-turn')}")
    print()

    for i, m in enumerate(unique_matchups, 1):
        elo_a = rankings.get(m["hypothesis_a"], 1500)
        elo_b = rankings.get(m["hypothesis_b"], 1500)
        dtype = "🔥" if m["debate_type"] == "multi-turn" else "⚡"
        print(f"  {dtype} Match {i}: [{m['hypothesis_a']}](Elo:{elo_a}) vs [{m['hypothesis_b']}](Elo:{elo_b})")

    # 保存对阵表
    iteration = state["current_iteration"]
    matchup_file = f"{STATE_DIR}/tournaments/matchups-iter{iteration}.json"
    with open(matchup_file, "w", encoding="utf-8") as f:
        json.dump({"iteration": iteration, "matchups": unique_matchups, "k_factor": get_k_factor(state)}, f, ensure_ascii=False, indent=2)

    print(f"\n✓ 对阵表已保存: {matchup_file}")
    return unique_matchups


def record_result(h_a: str, h_b: str, winner: str, reasoning: str):
    """记录对决结果并更新 Elo。"""
    state = load_state()
    k = get_k_factor(state)

    # 获取当前 Elo
    rankings = {h["id"]: h for h in state["elo_rankings"]}
    elo_a = rankings.get(h_a, {"elo": 1500})["elo"]
    elo_b = rankings.get(h_b, {"elo": 1500})["elo"]

    # 计算结果
    if winner == h_a:
        result = 1.0
    elif winner == h_b:
        result = 0.0
    else:
        result = 0.5

    new_elo_a, new_elo_b = compute_elo(elo_a, elo_b, result, k)

    # 更新排名
    if h_a in rankings:
        rankings[h_a]["elo"] = new_elo_a
    else:
        rankings[h_a] = {"id": h_a, "elo": new_elo_a, "rank": 0}

    if h_b in rankings:
        rankings[h_b]["elo"] = new_elo_b
    else:
        rankings[h_b] = {"id": h_b, "elo": new_elo_b, "rank": 0}

    # 重新排名
    sorted_rankings = sorted(rankings.values(), key=lambda x: x["elo"], reverse=True)
    for i, h in enumerate(sorted_rankings, 1):
        h["rank"] = i

    state["elo_rankings"] = sorted_rankings
    save_state(state)

    # 输出
    delta_a = new_elo_a - elo_a
    delta_b = new_elo_b - elo_b
    print(f"✓ 对决结果: {h_a} vs {h_b} → 胜者: {winner}")
    print(f"  {h_a}: {elo_a} → {new_elo_a} ({'+' if delta_a >= 0 else ''}{delta_a})")
    print(f"  {h_b}: {elo_b} → {new_elo_b} ({'+' if delta_b >= 0 else ''}{delta_b})")


def summary():
    """输出锦标赛摘要。"""
    state = load_state()
    rankings = state.get("elo_rankings", [])

    if not rankings:
        print("✗ 尚无排名数据")
        return

    print(f"═══ 假设排名 (第 {state['current_iteration']} 轮, K={get_k_factor(state):.1f}) ═══")
    print(f"{'#':<3} {'ID':<12} {'Elo':<6} {'状态'}")
    print("─" * 40)

    for h in rankings:
        status = ""
        if h["elo"] < 1350:
            status = "⚠ 低活力"
        elif h["elo"] > 1650:
            status = "★ 领先"
        print(f"{h['rank']:<3} {h['id']:<12} {h['elo']:<6} {status}")

    # 稳定性指标
    active_count = len(state["hypothesis_pool"]["active"])
    eliminated_count = len(state["hypothesis_pool"]["eliminated"])
    print(f"\n活跃: {active_count} | 淘汰: {eliminated_count}")

    # 收益递减检查
    history = state.get("iteration_history", [])
    if len(history) >= 2:
        prev_top = history[-2].get("top_elo", 1500)
        curr_top = rankings[0]["elo"] if rankings else 1500
        gain = curr_top - prev_top
        print(f"本轮 Top Elo 增益: {'+' if gain >= 0 else ''}{gain}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)
    if sys.argv[1] in ("-h", "--help"):
        print_usage()
        sys.exit(0)

    cmd = sys.argv[1]

    if cmd == "generate-matchups":
        generate_matchups()
    elif cmd == "record-result":
        # 解析参数
        h_a = h_b = winner = reasoning = ""
        for i, arg in enumerate(sys.argv[2:], 2):
            if arg == "--match" and i + 1 < len(sys.argv):
                parts = sys.argv[i + 1].split(",")
                h_a, h_b = parts[0], parts[1]
            elif arg == "--winner" and i + 1 < len(sys.argv):
                winner = sys.argv[i + 1]
            elif arg == "--reasoning" and i + 1 < len(sys.argv):
                reasoning = sys.argv[i + 1]
        if not all([h_a, h_b, winner]):
            print("✗ 必须提供 --match H001,H003 --winner H001")
            sys.exit(1)
        record_result(h_a, h_b, winner, reasoning)
    elif cmd == "summary":
        summary()
    else:
        print(f"✗ 未知命令: {cmd}")
        sys.exit(1)
