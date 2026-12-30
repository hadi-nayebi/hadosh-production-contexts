"""Keep Chapter 3's spoken master separate from the paired visual directions."""
from pathlib import Path
import json, re
ROOT = Path(__file__).resolve().parent
ORDER = "average tokens crossing fleet invention idea noun grammar sail adjective origin suffix borrow return definition".split()

def verify(events, read, paired):
    assert [beat["id"] for beat in events] == ORDER
    assert read == "\n\n".join(r["spoken"] for r in events) + "\n"
    paragraphs = read.strip().split("\n\n")
    for r in events:
        lo, hi = r["paragraphs"]
        assert "\n\n".join(paragraphs[lo-1:hi]) == r["spoken"]
        assert r["spoken"] + "\n\n[" + r["picture"] + "]" in paired
    assert not re.search(r"[][(){}]|\bcamera\b|\bdotted\b|\bcyan\b|\bthree-story\b|\bframe [0-9]+\b",read,re.I)
    keys = ["Remember boatness", "first calculation", "text calculator", "two tokens", "ride back", "inventions", "With an idea.", "They’re nouns.", "grammar subspace", "raise the sail", "sail away", "a verb.", "an adjective.", "one common origin", "Its cleverness.", "Lightness.", "Ness is a suffix.", "boat was already a noun", "What makes a boat a boat.", "Boat plus ness.", "dictionary.", "A long, narrow boat you move with a paddle.", "dictionary backwards?", "get back to canoe?"]
    positions = [read.index(k) for k in keys]
    assert positions == sorted(positions)
    assert read.count(keys[-3]) == 1 and read.strip().endswith(keys[-1])
    assert "floats" not in read and "cleverness" not in read.lower().split("common origin")[0]
    assert all("picture_guide" not in r for r in events), "Do not inherit study 01 timing"

if __name__ == "__main__":
    data=json.loads((ROOT/"events.json").read_text())
    read=(ROOT/"Unit-10-proposed.txt").read_text()
    paired=(ROOT/"Unit-10-picture-script.md").read_text()
    verify(data,read,paired)
    print(len(data), "paired beats,", len(read.split()), "spoken words. Recording pending.")
