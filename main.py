"""ETH tomorrow call: ingest the forecast line, triage it, publish the verdict."""

import json
import os
import unicodedata

ROOF = 600
NAME = "eth-tomorrow"


def ingest():
    where = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")
    with open(where, "rb") as fh:
        blob = fh.read()
    text = blob.decode("utf-8")
    return unicodedata.normalize("NFC", text).strip()


def triage(line):
    tiers = {
        "fits_roof": len(line) <= ROOF,
        "has_call": "ETH" in line and "$" in line,
        "has_invalidation": "invalidation" in line.lower(),
        "not_blank": bool(line),
    }
    tiers["tier_all"] = all(tiers.values())
    return tiers


def publish(line):
    stage_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(stage_dir, exist_ok=True)
    final = os.path.join(stage_dir, "entry.txt")
    with open(final, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return {"written": True, "path": final}


if __name__ == "__main__":
    line = ingest()
    tiers = triage(line)
    record = {"name": NAME, "tiers": tiers, "chars": len(line), "word_count": len(line.split())}
    record["publish"] = publish(line)
    print(json.dumps(record))
