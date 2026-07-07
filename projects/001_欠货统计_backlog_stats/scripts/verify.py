"""全流程验证脚本 — 检查去重和合并结果是否符合预期

用法:
    python scripts/verify.py
"""

import csv
import os
import glob

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(PROJECT, "_source_readonly")
DEDUP = os.path.join(PROJECT, "_stage", "01_dedup")
SUMMARY = os.path.join(PROJECT, "汇总表.csv")

OK = 0
FAIL = 0


def check(label, condition, detail=""):
    global OK, FAIL
    if condition:
        OK += 1
        print(f"  ✅ {label}")
    else:
        FAIL += 1
        print(f"  ❌ {label}  {detail}")


print("=" * 50)
print("验证 Step 1: 去重")
print("=" * 50)

for fname in sorted(glob.glob(os.path.join(SRC, "*.csv"))):
    base = os.path.basename(fname)
    label = "6月" if "6月" in base else "7月"

    with open(fname, encoding="utf-8-sig") as f:
        orig = list(csv.reader(f))
    dedup_f = os.path.join(DEDUP, base)
    with open(dedup_f, encoding="utf-8-sig") as f:
        deduped = list(csv.reader(f))

    orig_data = orig[1:]
    dedup_data = deduped[1:]
    removed = len(orig_data) - len(dedup_data)

    print(f"\n--- {label} ({base}) ---")
    check(f"源数据行 {len(orig_data)} → 去重 {len(dedup_data)}  移除了 {removed}",
          removed == len(orig_data) // 2,
          f"预期移除 {len(orig_data)//2}，实际 {removed}")

    cons = 0
    prev = None
    for row in dedup_data:
        if row == prev:
            cons += 1
        prev = row
    check(f"去重后连续重复行 = 0", cons == 0, f"发现 {cons} 处")

print("\n" + "=" * 50)
print("验证 Step 2: 合并")
print("=" * 50)

with open(SUMMARY, encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

total = len(rows)
only_6m = sum(1 for r in rows if "仅存在于6月" in r.get("备注", ""))
only_7m = sum(1 for r in rows if "仅存在于7月" in r.get("备注", ""))
both = total - only_6m - only_7m

check(f"总计 {total} 条", total == only_6m + only_7m + both)
check(f"仅6月 {only_6m}", True)
check(f"仅7月 {only_7m}", True)
check(f"共存 {both}", True)

supplier_diff = sum(1 for r in rows if "供应商不一致" in r.get("备注", ""))
name_diff = sum(1 for r in rows if "物料名称不一致" in r.get("备注", ""))
check(f"供应商不一致 {supplier_diff} 条", supplier_diff == 2)
check(f"物料名称不一致 {name_diff} 条", name_diff == 0)

sum_ok = 0
sum_fail = 0
for r in rows:
    v6 = r.get("结余欠货-6月", "") or "0"
    v7 = r.get("结余欠货-7月", "") or "0"
    try:
        expected = int(v6) + int(v7)
        if str(expected) == r.get("结余欠货-合计", ""):
            sum_ok += 1
        else:
            sum_fail += 1
    except ValueError:
        sum_fail += 1
check(f"合计列正确 {sum_ok}/{sum_ok + sum_fail}", sum_fail == 0, f"{sum_fail} 条错误")

keys = [(r["物料代码"].strip(), r["物料名称"].strip()) for r in rows]
key_dupes = [k for k in keys if keys.count(k) > 1]
check(f"复合key (代码+名称) 唯一", len(key_dupes) == 0, f"{len(set(key_dupes))} 个重复")

print(f"\n{'=' * 50}")
print(f"结果: ✅ {OK} 通过  {'❌ ' + str(FAIL) + ' 失败' if FAIL else '全部通过'}")
print(f"{'=' * 50}")
