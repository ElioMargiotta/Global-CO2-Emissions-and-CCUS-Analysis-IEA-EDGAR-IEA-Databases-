#!/usr/bin/env python3
import csv
import re
from pathlib import Path

in_path = Path('ccus_amine_vs_alternatives.txt')
out_path = Path('ccus_amine_vs_alternatives_converted.csv')

if not in_path.exists():
    raise SystemExit(f"Input file not found: {in_path}")

num_try_re = re.compile(r'^[+-]?[0-9]+([\.,][0-9]+)?([eE][+-]?[0-9]+)?$')

with in_path.open('r', encoding='utf-8') as fin, out_path.open('w', encoding='utf-8', newline='') as fout:
    writer = csv.writer(fout, delimiter=',', quoting=csv.QUOTE_MINIMAL)
    for line in fin:
        # Split on tabs (input appears tab-separated)
        cols = line.rstrip('\n').split('\t')
        newcols = []
        for c in cols:
            s = c.strip()
            if s == '':
                newcols.append('')
                continue
            # Try treating as number by replacing comma with dot and attempting float conversion
            cand = s.replace(',', '.')
            try:
                float(cand)
                newcols.append(cand)
            except Exception:
                newcols.append(s)
        writer.writerow(newcols)

print(f"Wrote CSV: {out_path}")
