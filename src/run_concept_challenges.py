"""Evaluate the v6 risk analyzer against the existing 16 synthetic challenges."""
import json
from engine import ROOT, get_key, embed, normalize_message, DetectorError
from semantic_tools import risk_index, risk_assessment

def main():
    key=get_key()
    vectors=risk_index(key)
    tests=json.loads((ROOT/"data"/"challenges.json").read_text(encoding="utf-8"))
    rows=[]
    for row in tests:
        result=risk_assessment(embed(normalize_message(row["text"]),key),vectors)
        collapsed="SUSPICIOUS" if result["level"] in ("HIGH CONCERN","ELEVATED") else result["level"]
        rows.append({**row,**result,"collapsed":collapsed,"match":collapsed==row["expected"]})
        print(f'{row["id"]} {row["language"]}: expected {row["expected"]}, got {result["level"]}')
    known=[x for x in rows if x["expected"]!="UNCERTAIN"]
    ambiguity=[x for x in rows if x["expected"]=="UNCERTAIN"]
    report={"note":"Synthetic authored challenge set; high and elevated both map to suspicious for scoring. Not independent real-world labels.",
            "known_matches":sum(x["match"] for x in known),"known_total":len(known),
            "ambiguous_uncertain":sum(x["match"] for x in ambiguity),"ambiguous_total":len(ambiguity),"details":rows}
    (ROOT/"concept_challenge_results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{report['known_matches']}/{report['known_total']} known-label matches; {report['ambiguous_uncertain']}/{report['ambiguous_total']} ambiguous cases uncertain.")
    print("Saved concept_challenge_results.json")
if __name__=="__main__":
    try: main()
    except DetectorError as e: print("Evaluation incomplete:",e)
