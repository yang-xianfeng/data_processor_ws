"""Step 02 (v1): 以"物料代码"为唯一 key 并集合并（原始版本）

注意: 此版本用物料代码作字典 key。
若同一代码对应不同物料名称（如 100.1270.021 左/右），后读的会覆盖先读的。
修复版本见 merge.py（使用 (代码, 名称) 复合 key）。

用法:
    python scripts/merge_v1_single_key.py
"""

import csv
import os
import shutil
import glob
from datetime import datetime

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE_DEDUP = os.path.join(PROJECT, "_stage", "01_dedup")
STAGE_MERGE = os.path.join(PROJECT, "_stage", "02_merge")
ARCHIVE = os.path.join(PROJECT, "_stage", "archive")
OUTPUT = os.path.join(PROJECT, "汇总表.csv")


def timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def read_csv_to_dict(filepath, key_col="物料代码"):
    result = {}
    with open(filepath, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = row[key_col].strip()
            result[key] = row
    return result


def coerce_number(val):
    if val is None or val.strip() == "":
        return None
    try:
        return int(val)
    except ValueError:
        try:
            return float(val)
        except ValueError:
            return None


def main():
    os.makedirs(STAGE_MERGE, exist_ok=True)
    os.makedirs(ARCHIVE, exist_ok=True)

    work_files = []
    for src in sorted(glob.glob(os.path.join(STAGE_DEDUP, "*.csv"))):
        dst = os.path.join(STAGE_MERGE, os.path.basename(src))
        shutil.copy2(src, dst)
        work_files.append(dst)
        print(f"  copied -> {dst}")

    data_6m = {}
    data_7m = {}
    for fpath in work_files:
        basename = os.path.basename(fpath)
        if "6月" in basename:
            data_6m = read_csv_to_dict(fpath)
        elif "7月" in basename:
            data_7m = read_csv_to_dict(fpath)

    if not data_6m or not data_7m:
        print("ERROR: Could not find both 6m and 7m CSV files")
        return

    all_keys = set(data_6m.keys()) | set(data_7m.keys())

    out_columns = ["物料代码"]

    name_differs = False
    supplier_differs = False
    for k in all_keys:
        r6 = data_6m.get(k)
        r7 = data_7m.get(k)
        if r6 and r7:
            if r6.get("物料名称", "").strip() != r7.get("物料名称", "").strip():
                name_differs = True
            if r6.get("供应商", "").strip() != r7.get("供应商", "").strip():
                supplier_differs = True

    if name_differs:
        out_columns += ["物料名称_6月", "物料名称_7月"]
    else:
        out_columns.append("物料名称")

    if supplier_differs:
        out_columns += ["供应商_6月", "供应商_7月"]
    else:
        out_columns.append("供应商")

    out_columns += ["结余欠货-6月", "结余欠货-7月", "结余欠货-合计", "备注"]

    out_rows = [out_columns]
    for k in sorted(all_keys):
        r6 = data_6m.get(k)
        r7 = data_7m.get(k)
        notes = []

        row = [k]

        if name_differs:
            row.append(r6["物料名称"] if r6 else "")
            row.append(r7["物料名称"] if r7 else "")
            if r6 and r7 and r6["物料名称"].strip() != r7["物料名称"].strip():
                notes.append("物料名称不一致")
        else:
            name_val = (r6 or r7).get("物料名称", "")
            row.append(name_val)

        if supplier_differs:
            row.append(r6["供应商"] if r6 else "")
            row.append(r7["供应商"] if r7 else "")
            if r6 and r7 and r6["供应商"].strip() != r7["供应商"].strip():
                notes.append("供应商不一致")
        else:
            sup_val = (r6 or r7).get("供应商", "")
            row.append(sup_val)

        val_6m = (r6.get("结余欠货-6月", "") if r6 else "")
        row.append(val_6m)

        val_7m = (r7.get("结余欠货-7月", "") if r7 else "")
        row.append(val_7m)

        n6 = coerce_number(val_6m) or 0
        n7 = coerce_number(val_7m) or 0
        total = n6 + n7
        row.append(str(total))

        if not r6:
            notes.append("仅存在于7月")
        if not r7:
            notes.append("仅存在于6月")
        row.append("; ".join(notes) if notes else "")

        out_rows.append(row)

    merge_result = os.path.join(STAGE_MERGE, "汇总表.csv")
    with open(merge_result, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(out_rows)

    shutil.copy2(merge_result, OUTPUT)

    print(f"\n  汇总表写入: {merge_result}")
    print(f"  汇总表复制: {OUTPUT}")
    print(f"  总计: {len(out_rows) - 1} 条物料 (并集)")

    ts = timestamp()
    archive_path = os.path.join(ARCHIVE, f"02_merge_{ts}")
    os.makedirs(archive_path, exist_ok=True)
    for f in os.listdir(STAGE_MERGE):
        shutil.copy2(os.path.join(STAGE_MERGE, f), archive_path)
    print(f"  archived -> {archive_path}")


if __name__ == "__main__":
    main()
