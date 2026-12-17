"""Kavach V8 interactive CLI; use the dashboard for multilingual display."""
from engine import get_key,DetectorError
from intent_screen import intent_index,screen

def main():
    print("KAVACH V8 | Multilingual message screening prototype")
    print("Use synthetic or carefully redacted text. Messages are sent to BharatGen.")
    print("No result verifies a sender or guarantees safety.")
    key=get_key()
    vectors=intent_index(key)
    print("Ready: V8 semantic anchors indexed.")
    while True:
        text=input("\nEnter test message (or /quit): ").strip()
        if text=="/quit": break
        if not text: continue
        try:
            result=screen(text,key,vectors)
            print("Decision:",result["level"])
            print(result.get("reason") or result["evidence_reason"])
            for name in ("risk_similarity","protective_similarity","ordinary_similarity","ambiguity_similarity"):
                if name in result: print(name.replace("_"," ").capitalize()+":",result[name])
            for item in result.get("candidate_indicators",[]): print(" -",item["description"])
            print("Similarity is not a fraud probability. Verify the sender independently.")
        except DetectorError as e:
            print("Analysis unavailable:",e)

if __name__=="__main__":
    try: main()
    except (DetectorError,OSError) as e: print("Setup unavailable:",e)
