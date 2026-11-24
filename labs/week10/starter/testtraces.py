import json
from collections import Counter
from loader import condition_of

traces = [json.loads(l) for l in open("artifacts/traces.jsonl")]

# Pour chaque semaine, combien de conditions distinctes par case_id ?
for week in (5, 8, 9):
    ws = [t for t in traces if t["week"] == week]
    per_case = Counter()
    for t in ws:
        per_case[t["case_id"]] += 1
    multi = Counter()
    for t in ws:
        multi[t["case_id"]]  # compte brut
    # le vrai test :
    conds_by_case = {}
    for t in ws:
        conds_by_case.setdefault(t["case_id"], set()).add(condition_of(t))
    n_multi = sum(1 for s in conds_by_case.values() if len(s) >= 2)
    print(f"week {week}: {len(ws)} runs, {len(conds_by_case)} cases, "
          f"{n_multi} multi-condition cases")
    # montre les 3 premiers cas et leurs conditions
    for cid, s in list(conds_by_case.items())[:3]:
        print(f"   {cid!r}: conditions={s}")