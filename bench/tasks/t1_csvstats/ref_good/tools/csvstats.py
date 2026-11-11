import csv, sys
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for col in rows[0]:
    vals = [r[col] for r in rows if r[col] != ""]
    try:
        nums = [float(v) for v in vals]
    except ValueError:
        continue
    if nums:
        print(f"{col}: 개수 {len(nums)}, 평균 {sum(nums)/len(nums):.2f}, 최소 {min(nums):g}, 최대 {max(nums):g}")
