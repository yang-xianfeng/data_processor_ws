"""Step 01: CSV 连续重复行去重 (从 scripts/ 目录运行)

流程:
  1. 从 _source_readonly/ 复制到 _stage/01_dedup/
  2. 用 csv.reader 解析（处理嵌入换行符）
  3. 移除连续重复行
  4. 写入 _stage/01_dedup/ 下的工作文件
  5. 归档到 _stage/archive/01_dedup_<timestamp>/

用法:
    python scripts/dedup.py
"""

import csv
import os
import shutil
import glob
from datetime import datetime

# 脚本在 scripts/ 下，项目根目录在上层
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(PROJECT, "_source_readonly")
STAGE = os.path.join(PROJECT, "_stage", "01_dedup")
ARCHIVE = os.path.join(PROJECT, "_stage", "archive")


def timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def backup_for_rollback(src_dir, archive_name):
    """Archive current state for rollback."""
    os.makedirs(ARCHIVE, exist_ok=True)
    dest = os.path.join(ARCHIVE, archive_name)
    shutil.copytree(src_dir, dest)
    return dest


def dedup_file(filepath):
    """Read CSV, remove consecutive duplicate data rows, rewrite."""
    with open(filepath, encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = rows[0]
    data = rows[1:]

    deduped = [header]
    prev = None
    removed = []
    for row in data:
        if row != prev:
            deduped.append(row)
        else:
            removed.append(row)
        prev = row

    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(deduped)

    return len(data), len(deduped) - 1, len(removed), removed


def main():
    # Step 1: copy raw source files into stage/01_dedup/
    os.makedirs(STAGE, exist_ok=True)
    for src in sorted(glob.glob(os.path.join(RAW, "*.csv"))):
        dst = os.path.join(STAGE, os.path.basename(src))
        shutil.copyfile(src, dst)  # copy data only, don't preserve 444 permissions
        print(f"  copied → {dst}")

    # Step 2: dedup each file
    for fpath in sorted(glob.glob(os.path.join(STAGE, "*.csv"))):
        basename = os.path.basename(fpath)
        print(f"\n=== 01_dedup: {basename} ===")
        raw_n, uniq_n, dup_n, _ = dedup_file(fpath)
        print(f"  {raw_n} data rows → {uniq_n} unique (removed {dup_n} duplicates)")

    # Step 3: archive for rollback
    ts = timestamp()
    archive_path = backup_for_rollback(STAGE, f"01_dedup_{ts}")
    print(f"\n  archived → {archive_path}")


if __name__ == "__main__":
    main()
