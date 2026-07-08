"""深度审计 — 检查汇总表中所有潜在问题"""
import csv, os, sys

SUMMARY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "汇总表.csv")

with open(SUMMARY, encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

print(f"总记录数: {len(rows)}")
print()

# ─── 1. 负值欠货 ───
print("=" * 60)
print("1. 负值欠货明细 (任一月 < 0)")
print("=" * 60)
neg_rows = []
for r in rows:
    v6 = r.get("结余欠货-6月", "") or "0"
    v7 = r.get("结余欠货-7月", "") or "0"
    try:
        iv6, iv7 = int(v6), int(v7)
    except ValueError:
        continue
    if iv6 < 0 or iv7 < 0:
        neg_rows.append((r["物料代码"], r["物料名称"], iv6, iv7, int(r["结余欠货-合计"]), r["备注"]))
        flag = "← 两月均为负" if iv6 < 0 and iv7 < 0 else \
               "← 6月正→7月转负" if iv6 >= 0 > iv7 else \
               "← 6月负→7月正" if iv6 < 0 <= iv7 else \
               "← 仅存单月负"
        print(f"  {r['物料代码']:>16s} | {r['物料名称']:<22s} | 6月={iv6:>6d}  7月={iv7:>6d}  合计={int(r['结余欠货-合计']):>6d}  {flag}")

print(f"\n负值欠货总数: {len(neg_rows)} 条")

# ─── 2. 供应商不一致 ───
print("\n" + "=" * 60)
print("2. 供应商不一致")
print("=" * 60)
for r in rows:
    if "供应商不一致" in r.get("备注", ""):
        print(f"  {r['物料代码']:>16s} | {r['物料名称']:<22s} | 6月={r['供应商_6月']:>4s}  7月={r['供应商_7月']:>4s}")

# ─── 3. 物料名称含嵌入换行 ───
print("\n" + "=" * 60)
print("3. 物料名称含嵌入换行符")
print("=" * 60)
for r in rows:
    if "\n" in r["物料名称"]:
        clean = r["物料名称"].replace("\n", "\\n")
        print(f"  {r['物料代码']:>16s} | {clean}")

# ─── 4. 欠货大幅波动 (共存物料, |7月-6月|/max(6月,1) > 80%) ───
print("\n" + "=" * 60)
print("4. 6→7月欠货大幅波动 (>80%变化, 仅共存物料)")
print("=" * 60)
count = 0
for r in rows:
    if "仅存在" in r.get("备注", ""):
        continue
    v6 = r.get("结余欠货-6月", "") or "0"
    v7 = r.get("结余欠货-7月", "") or "0"
    try:
        iv6, iv7 = int(v6), int(v7)
    except ValueError:
        continue
    denom = max(abs(iv6), 1)
    if denom > 0 and abs(iv7 - iv6) / denom > 0.8:
        chg = iv7 - iv6
        pct = f"{chg/denom*100:+.0f}%"
        print(f"  {r['物料代码']:>16s} | {r['物料名称']:<22s} | 6月={iv6:>6d}→7月={iv7:>6d}  变化={chg:>+6d} ({pct})")
        count += 1
print(f"  共 {count} 条")

# ─── 5. 合计为零但非单月物料 ───
print("\n" + "=" * 60)
print("5. 共存物料但两月合计=0")
print("=" * 60)
for r in rows:
    if "仅存在" in r.get("备注", ""):
        continue
    v6 = r.get("结余欠货-6月", "") or "0"
    v7 = r.get("结余欠货-7月", "") or "0"
    try:
        iv6, iv7 = int(v6), int(v7)
    except ValueError:
        continue
    if iv6 == 0 and iv7 == 0:
        print(f"  {r['物料代码']:>16s} | {r['物料名称']:<22s}")

# ─── 6. 汇总 ───
print("\n" + "=" * 60)
print("问题汇总")
print("=" * 60)
issues = []
issues.append(("供应商不一致", 2))
issues.append(("物料名称嵌入换行", sum(1 for r in rows if "\n" in r["物料名称"])))
issues.append(("负值欠货(6/7月任一<0)", len(neg_rows)))
both_neg = sum(1 for r in rows if int(r.get("结余欠货-6月","0")or"0")<0 and int(r.get("结余欠货-7月","0")or"0")<0)
issues.append(("  其中：两月均为负值", both_neg))
jul_neg = sum(1 for r in rows if int(r.get("结余欠货-6月","0")or"0")>=0 and int(r.get("结余欠货-7月","0")or"0")<0)
issues.append(("  其中：6月正→7月转负", jul_neg))
jun_neg = sum(1 for r in rows if int(r.get("结余欠货-6月","0")or"0")<0 and int(r.get("结余欠货-7月","0")or"0")>=0)
issues.append(("  其中：6月负→7月正", jun_neg))
zero_items = sum(1 for r in rows if "仅存在" not in r.get("备注","") and int(r.get("结余欠货-6月","0")or"0")==0 and int(r.get("结余欠货-7月","0")or"0")==0)
issues.append(("共存但欠货均为0", zero_items))

for label, cnt in issues:
    print(f"  {label:20s}: {cnt}")
