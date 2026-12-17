"""Collect the completed live V8 test into the official evaluation folder."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
d=json.loads((root/"v8_results.json").read_text(encoding="utf-8"))
rows=d["details"]
if len(rows)!=27 or d["dataset"]!="v8_challenges.json":
    raise SystemExit("Not a complete V8 fresh evaluation.")
out=root.parent/"evaluation";out.mkdir(exist_ok=True)
(out/"v8_fraud_live.json").write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
languages=sorted({r["language"] for r in rows})
summary=f"""# Current V8 live fraud evaluation
- Known label matches: {d['known_matches']}/{d['known_total']}
- Known label uncertain: {d['known_uncertain']}
- Wrong definitive known decisions: {d['wrong_definitive']}
- Expected ambiguous cases correctly uncertain: {d['ambiguous_uncertain']}/{d['ambiguous_total']}
- Languages: {', '.join(languages)}
- Total synthetic cases: {len(rows)}

Full inputs, outputs and scores: v8_fraud_live.json. Labels are author-created synthetic judgments, not independent real-world validation; no fraud probability or safety guarantee.
"""
(out/"v8_summary.md").write_text(summary,encoding="utf-8")
print(summary)
print("Saved evaluation/v8_summary.md and evaluation/v8_fraud_live.json")
