#!/usr/bin/env python3
"""
passport_manager.py — Research Passport 科研护照管理
====================================================
用途：跨对话追踪科研进度（keyanlun 七层模型 + 五步法状态）

用法：
  python scripts/passport_manager.py --show           # 显示当前状态
  python scripts/passport_manager.py --update-layer 3 # 更新层级
  python scripts/passport_manager.py --step-complete 分  # 标记五步法步骤完成
  python scripts/passport_manager.py --add-milestone "完成首轮文献检索"
  python scripts/passport_manager.py --init           # 初始化新项目护照

数据文件：~/.hermes/research-passport.json
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

# ============================================================
# 配置
# ============================================================

PASSPORT_PATH = Path.home() / ".hermes" / "research-passport.json"

FIVE_STEPS = ["搜", "聚", "分", "验", "合"]
FIVE_STEPS_EN = {
    "搜": "search", "聚": "collect", "分": "classify",
    "验": "validate", "合": "synthesize"
}

LAYER_NAMES = {
    1: "选择导师/方向",
    2: "开题/找idea",
    3: "验证idea",
    4: "完成研究+论文",
    5: "毕业论文+答辩",
    6: "毕业后去向",
    7: "青年教师",
}

DEFAULT_PASSPORT = {
    "project": "Morchella_AI_Scientist",
    "created": datetime.now().isoformat(),
    "current_layer": 2,
    "layer_history": [
        {
            "layer": 1,
            "status": "completed",
            "started": "2026-07-01",
            "completed": "2026-07-09",
            "output_summary": "研究方向确定：多模态AI驱动的羊肚菌干燥动态风味演化预测。平台决策：GC-IMS缺失→HS-SPME-GC-MS升级替代+分层MVE路线。",
            "artifacts": [
                "CLAUDE.md",
                "knowledge/Ideas/decision_volatile_platform.md",
                "reports/init_report.md"
            ]
        }
    ],
    "five_steps_progress": {
        "搜": "completed",
        "聚": "completed",
        "分": "in_progress",
        "验": "pending",
        "合": "pending"
    },
    "active_agents": ["Literature", "Gap_Discovery"],
    "next_recommended": "Gap Discovery → Hypothesis → MVE 验证",
    "milestones": [
        {"date": "2026-07-09", "event": "项目初始化完成：12 Agent + 目录结构 + 首轮12篇文献矩阵"},
        {"date": "2026-07-09", "event": "v2.0 升级：融入keyanlun七层模型+五步法+Research Passport"}
    ],
    "last_updated": datetime.now().isoformat()
}


# ============================================================
# 护照操作
# ============================================================

def load_passport():
    """加载护照，不存在则初始化"""
    if PASSPORT_PATH.exists():
        with open(PASSPORT_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_passport(data):
    """保存护照"""
    PASSPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    data["last_updated"] = datetime.now().isoformat()
    with open(PASSPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def init_passport():
    """初始化护照"""
    if PASSPORT_PATH.exists():
        print(f"⚠ Passport 已存在：{PASSPORT_PATH}")
        print("  如需重置，请先删除该文件。")
        return None
    save_passport(DEFAULT_PASSPORT)
    print(f"✅ Research Passport 已创建：{PASSPORT_PATH}")
    return DEFAULT_PASSPORT


def show_passport(data):
    """显示当前状态"""
    if not data:
        print("⚠ 未找到 Research Passport。运行 --init 初始化。")
        return

    layer = data["current_layer"]
    steps = data["five_steps_progress"]

    print("\n" + "=" * 60)
    print(f"  🧬 Research Passport — {data['project']}")
    print("=" * 60)
    print(f"\n  📅 创建：{data['created'][:10]}")
    print(f"  🔄 更新：{data['last_updated'][:19]}")
    print(f"\n  📍 当前层级：第{layer}层 — {LAYER_NAMES.get(layer, '未知')}")
    print(f"\n  🎯 五步法进度：")
    for step in FIVE_STEPS:
        status = steps.get(step, "pending")
        icon = {"completed": "✅", "in_progress": "🔄", "pending": "⏳"}.get(status, "❓")
        step_en = FIVE_STEPS_EN.get(step, step)
        print(f"     {icon} 【{step}】{step_en}: {status}")

    print(f"\n  🤖 激活的 Agent：{', '.join(data.get('active_agents', []))}")
    print(f"  👉 下一步推荐：{data.get('next_recommended', '待定')}")

    print(f"\n  📌 里程碑：")
    for m in data.get("milestones", []):
        print(f"     {m['date']} — {m['event']}")

    if data.get("layer_history"):
        print(f"\n  📜 层级历史：")
        for h in data["layer_history"]:
            icon = "✅" if h["status"] == "completed" else "🔄"
            print(f"     {icon} 第{h['layer']}层: {h.get('output_summary', '')[:60]}...")

    print("\n" + "=" * 60)


def update_layer(data, new_layer):
    """更新当前层级"""
    old_layer = data["current_layer"]
    if new_layer == old_layer:
        print(f"  已在第{old_layer}层，无需更新。")
        return

    # 记录层级转换
    data["layer_history"].append({
        "layer": old_layer,
        "status": "completed",
        "completed": datetime.now().isoformat(),
        "output_summary": f"推进至第{new_layer}层：{LAYER_NAMES.get(new_layer, '')}"
    })
    data["current_layer"] = new_layer
    print(f"✅ 层级更新：第{old_layer}层 → 第{new_layer}层（{LAYER_NAMES.get(new_layer, '')}）")


def update_step(data, step, status="completed"):
    """更新五步法步骤状态"""
    if step not in FIVE_STEPS:
        print(f"⚠ 无效步骤：{step}。可选：{', '.join(FIVE_STEPS)}")
        return
    old_status = data["five_steps_progress"].get(step, "pending")
    data["five_steps_progress"][step] = status
    print(f"✅ 五步法【{step}】：{old_status} → {status}")


def add_milestone(data, event):
    """添加里程碑"""
    data["milestones"].append({
        "date": datetime.now().strftime("%Y-%m-%d"),
        "event": event
    })
    print(f"✅ 里程碑添加：{event}")


# ============================================================
# CLI
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="Research Passport 科研护照管理")
    parser.add_argument("--show", action="store_true", help="显示当前状态")
    parser.add_argument("--init", action="store_true", help="初始化新护照")
    parser.add_argument("--update-layer", type=int, choices=range(1, 8), help="更新层级 (1-7)")
    parser.add_argument("--step-complete", choices=FIVE_STEPS, help="标记五步法步骤为完成")
    parser.add_argument("--step-start", choices=FIVE_STEPS, help="标记五步法步骤为进行中")
    parser.add_argument("--add-milestone", help="添加里程碑")
    parser.add_argument("--set-agent", nargs="+", help="设置当前激活的 Agent")

    args = parser.parse_args()

    # 初始化
    if args.init:
        data = init_passport()
        if data:
            show_passport(data)
        return

    # 加载
    data = load_passport()
    if not data:
        print("⚠ 未找到 Research Passport。")
        print("  运行 python scripts/passport_manager.py --init 初始化")
        return

    # 操作
    changed = False

    if args.update_layer:
        update_layer(data, args.update_layer)
        changed = True

    if args.step_complete:
        update_step(data, args.step_complete, "completed")
        changed = True

    if args.step_start:
        update_step(data, args.step_start, "in_progress")
        changed = True

    if args.add_milestone:
        add_milestone(data, args.add_milestone)
        changed = True

    if args.set_agent:
        data["active_agents"] = args.set_agent
        print(f"✅ 激活 Agent：{args.set_agent}")
        changed = True

    if changed:
        save_passport(data)

    # 显示
    if args.show or not changed:
        show_passport(data)


if __name__ == "__main__":
    main()
