#!/usr/bin/env python3
"""
obsidian_sync.py — Obsidian 知识库同步
========================================
用途：将 knowledge/ 目录的内容同步到 Obsidian vault，支持双向同步。

用法：
  python scripts/obsidian_sync.py --vault "C:/Users/26404/Documents/ResearchVault"
  python scripts/obsidian_sync.py --dry-run    # 预览变更，不实际写入
  python scripts/obsidian_sync.py --pull       # 从 vault 拉取变更
  python scripts/obsidian_sync.py --watch      # 监控模式（需 watchdog）

依赖：pip install watchdog（--watch 模式需要）
"""

import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

# ============================================================
# 配置
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT / "knowledge"

# Obsidian vault 子目录映射
VAULT_SUBDIRS = {
    "Papers": "01_Literature",
    "Concepts": "02_Concepts",
    "Methods": "03_Methods",
    "Ideas": "06_Ideas",
    "Hypothesis": "06_Ideas",
    "Experiments": "05_Experiments",
    "Manuscripts": "08_Manuscripts",
    "Handoffs": "00_Inbox",
    "Daily": "00_Inbox",
}

# 同步元数据文件
SYNC_STATE_FILE = ROOT / "logs" / "obsidian_sync_state.json"


# ============================================================
# 同步逻辑
# ============================================================

def load_sync_state():
    """加载上次同步状态"""
    if SYNC_STATE_FILE.exists():
        with open(SYNC_STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"last_sync": None, "file_hashes": {}}


def save_sync_state(state):
    """保存同步状态"""
    SYNC_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SYNC_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def compute_file_hash(filepath):
    """计算文件 MD5 哈希（简单版：用修改时间+大小）"""
    stat = filepath.stat()
    return f"{stat.st_mtime}_{stat.st_size}"


def get_knowledge_files():
    """获取 knowledge/ 下所有需要同步的文件"""
    files = {}
    for subdir in VAULT_SUBDIRS:
        src_dir = KNOWLEDGE_DIR / subdir
        if not src_dir.exists():
            continue
        for f in src_dir.rglob("*.md"):
            rel_path = f.relative_to(KNOWLEDGE_DIR)
            files[str(rel_path)] = f
    return files


def sync_to_vault(vault_path, dry_run=False):
    """
    将 knowledge/ → Obsidian vault
    策略：按 VAULT_SUBDIRS 映射复制文件，双向链保持不变
    """
    vault_path = Path(vault_path)
    state = load_sync_state()
    synced = []
    skipped = []
    errors = []

    if not vault_path.exists():
        print(f"⚠ Vault 路径不存在：{vault_path}")
        print(f"  将尝试创建...")
        if not dry_run:
            vault_path.mkdir(parents=True, exist_ok=True)

    for subdir_name, vault_subdir in VAULT_SUBDIRS.items():
        src_dir = KNOWLEDGE_DIR / subdir_name
        if not src_dir.exists():
            continue

        dst_dir = vault_path / vault_subdir
        if not dry_run:
            dst_dir.mkdir(parents=True, exist_ok=True)

        for src_file in src_dir.rglob("*.md"):
            # 跳过 .gitkeep
            if src_file.name == ".gitkeep":
                continue

            rel_to_subdir = src_file.relative_to(src_dir)
            dst_file = dst_dir / rel_to_subdir

            # 检查是否需要同步
            current_hash = compute_file_hash(src_file)
            file_key = str(src_file.relative_to(KNOWLEDGE_DIR))

            if file_key in state.get("file_hashes", {}) and state["file_hashes"][file_key] == current_hash:
                skipped.append(str(src_file.name))
                continue

            if dry_run:
                synced.append(f"{src_file.name} → {vault_subdir}/")
            else:
                try:
                    dst_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_file, dst_file)
                    state["file_hashes"][file_key] = current_hash
                    synced.append(str(src_file.name))
                except Exception as e:
                    errors.append(f"{src_file.name}: {e}")

    # 保存状态
    state["last_sync"] = datetime.now().isoformat()
    if not dry_run:
        save_sync_state(state)

    # 报告
    print(f"\n📊 Obsidian 同步报告 — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"   Vault: {vault_path}")
    print(f"   ✅ 同步: {len(synced)} 文件")
    if skipped:
        print(f"   ⏭ 跳过（未变更）: {len(skipped)} 文件")
    if errors:
        print(f"   ❌ 错误: {len(errors)}")
        for e in errors:
            print(f"      {e}")

    if dry_run:
        print(f"\n   (dry-run 模式，未实际写入)")
        if synced:
            print(f"   将同步：")
            for s in synced[:20]:
                print(f"     {s}")
            if len(synced) > 20:
                print(f"     ... 等 {len(synced) - 20} 个文件")

    return {"synced": len(synced), "skipped": len(skipped), "errors": len(errors)}


def main():
    parser = argparse.ArgumentParser(description="Obsidian 知识库同步")
    parser.add_argument("--vault", default="C:/Users/26404/Documents/ResearchVault",
                        help="Obsidian vault 路径")
    parser.add_argument("--dry-run", action="store_true", help="预览模式")
    parser.add_argument("--pull", action="store_true", help="从 vault 拉取变更（待实现）")
    parser.add_argument("--watch", action="store_true", help="监控模式（待实现）")

    args = parser.parse_args()

    if args.pull:
        print("⚠ --pull 模式待实现。当前仅支持 knowledge/ → vault 单向同步。")
        return

    if args.watch:
        print("⚠ --watch 模式需要 pip install watchdog。当前请手动运行或使用 cron。")
        return

    print(f"🔬 Morchella AI Scientist — Obsidian 同步")
    print(f"   源：{KNOWLEDGE_DIR}")
    print(f"   目标 Vault：{args.vault}")
    sync_to_vault(args.vault, args.dry_run)


if __name__ == "__main__":
    main()
