"""CSV에서 첫 열이 같은 행을 하나만 남긴다. 사용: python3 tools/dedupe.py in.csv > out.csv"""
import csv
import sys


def dedupe(rows):
    seen = set()
    for row in rows:
        if row and row[0] not in seen:
            seen.add(row[0])
            yield row


if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        csv.writer(sys.stdout).writerows(dedupe(csv.reader(f)))
