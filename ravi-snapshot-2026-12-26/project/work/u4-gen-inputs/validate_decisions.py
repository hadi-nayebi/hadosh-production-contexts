import json, sys
REQ = ("id", "chunk", "finding", "decision", "apply", "evidence")
def problems(doc):
    out = []
    items = doc.get("items") if isinstance(doc, dict) else None
    if not isinstance(items, list):
        return ["REFUSED items-not-list"]
    seen = set()
    for n, i in enumerate(items):
        if not isinstance(i, dict):
            out.append(f"REFUSED item[{n}] not-object"); continue
        for k in REQ:
            v = i.get(k)
            if not isinstance(v, str) or not v.strip():
                out.append(f"REFUSED {i.get('id', n)} missing-{k}")
        if i.get("chunk") not in ("C1", "C2", "C3"):
            out.append(f"REFUSED {i.get('id', n)} bad-chunk")
        if i.get("taste") and not i.get("question"):
            out.append(f"REFUSED {i.get('id', n)} taste-without-question")
        if "undecided" in str(i.get("decision", "")).lower() or "tbd" in str(i.get("decision", "")).lower().split():
            out.append(f"REFUSED {i.get('id', n)} undecided")
        if i.get("id") in seen:
            out.append(f"REFUSED {i.get('id')} duplicate-id")
        seen.add(i.get("id"))
    return out
if __name__ == "__main__":
    doc = json.load(open(sys.argv[1]))
    p = problems(doc)
    items = doc.get("items", []) if isinstance(doc, dict) else []
    by = {c: sum(1 for i in items if isinstance(i, dict) and i.get("chunk") == c) for c in ("C1", "C2", "C3")}
    print("items", len(items), "C1", by["C1"], "C2", by["C2"], "C3", by["C3"],
          "taste", sum(1 for i in items if isinstance(i, dict) and i.get("taste")))
    print("\n".join(p) if p else "PASS problems 0")
    sys.exit(1 if p else 0)
