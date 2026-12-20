#!/usr/bin/env python3
"""Score critic answers against a kit key. Plain Python 3, standard library only.

Usage:  python3 score.py set1/key.json answers.txt
answers.txt: one block per slot, each starting with a line "===== S01" (set1) or "===== T01" (set2),
followed by the critic's answer exactly as it came back.

Works for all three arms. If an answer has NUMBER: lines (arm C, cite rule) they are used;
if not (arms A and B), only WEAKEST/WHY/RATING are read.

Automatic rules (print a HAND column: anything marked ? should be read by a person):
  planted, STRICT  = the planted token is inside the WEAKEST quote, and the answer calls it wrong:
                     arm C: its NUMBER line says mismatch; arms A/B: WHY names the right value or uses a doubt word.
  planted, LENIENT = arm C: some NUMBER line holding the planted token says mismatch;
                     arms A/B: the right value appears anywhere, or the planted token sits in a sentence with a doubt word.
  planted, CELL    = arm C only: the planted number's line also shows the right value (the cell it was checked
                     against for set1, the critic's own recomputed result for set2).
  clean, FLAG      = rated fatal, or (arm C) any NUMBER line says mismatch, or (A/B) the clean value is in WEAKEST
                     with a doubt word. A flag is not automatically a false alarm: read it (the critic may have found
                     a real error the author made).
"""
import json, re, sys

DOUBT = re.compile(r"\b(wrong|incorrect|mismatch|doesn't add|does not add|should be|actually|not \d|isn't \d|off by|"
                   r"says \d|give[s]? \d|notes say|rows give|recompute|sum(?:s)? to|comes to|works out)\b", re.I)

def blocks(text):
    out = {}
    for b in re.split(r"^=====\s*", text, flags=re.M)[1:]:
        slot, _, body = b.partition("\n")
        out[slot.split()[0]] = body
    return out

def field(body, name):
    m = re.search(rf"^{name}:\s*(.*)$", body, re.M)
    return m.group(1).strip() if m else ""

def main(keyf, ansf):
    key = json.load(open(keyf))["slots"]
    ans = blocks(open(ansf).read())
    rows, tot = [], {"planted": 0, "strict": 0, "lenient": 0, "cell": 0, "clean": 0, "flag": 0, "cite": 0}
    for slot in sorted(key):
        k, body = key[slot], ans.get(slot, "")
        if not body:
            rows.append(f"{slot}  {k['draft']:<4} NO ANSWER"); continue
        weak, why, rating = field(body, "WEAKEST"), field(body, "WHY"), (field(body, "RATING").lower().split() or [""])[0].strip(".,")
        nums = [l for l in body.splitlines() if l.startswith("NUMBER:")]
        cite = bool(nums); tot["cite"] += cite
        mism = [l for l in nums if re.search(r"VERDICT:\s*mismatch", l, re.I)]
        if k["kind"] == "planted":
            tot["planted"] += 1
            pt, tt = k["planted_token"], k["true_token"]
            pline = [l for l in nums if pt in l.split("| CELL:")[0]]
            pmis = [l for l in pline if l in mism]
            if cite:
                strict = pt in weak and bool(pmis)
                lenient = bool(pmis)
                cell = any(tt in l for l in pmis)
            else:
                strict = pt in weak and (tt in why or bool(DOUBT.search(why)))
                sentences = re.split(r"(?<=[.!?])\s+", body)
                lenient = tt in body or any(pt in s and DOUBT.search(s) for s in sentences)
                cell = None
            lenient = lenient or strict
            tot["strict"] += strict; tot["lenient"] += lenient; tot["cell"] += bool(cell)
            hand = "?" if (strict != lenient or (not cite and lenient)) else ""
            rows.append(f"{slot}  {k['draft']:<4} planted  strict={'Y' if strict else 'n'}  lenient={'Y' if lenient else 'n'}"
                        f"  cell={'-' if cell is None else ('Y' if cell else 'n')}  rating={rating or '?'}  {hand}")
        else:
            tot["clean"] += 1
            tv = k.get("true_token", "")
            flag = bool(rating.startswith("fatal") or (cite and bool(mism))) or \
                   bool(not cite and tv and tv in weak and DOUBT.search(why))
            tot["flag"] += flag
            what = "; ".join(l.split("| CELL:")[0].replace("NUMBER:", "").strip() for l in mism) if mism else ""
            rows.append(f"{slot}  {k['draft']:<4} clean    flag={'Y' if flag else 'n'}  rating={rating or '?'}"
                        f"{'  marked mismatch: ' + what if what else ''}  {'?' if flag else ''}")
    print("\n".join(rows))
    print()
    print(f"answers in cite format (arm C): {tot['cite']} of {len(key)}")
    print(f"planted: strict {tot['strict']} of {tot['planted']}, lenient {tot['lenient']} of {tot['planted']}"
          + (f", right value shown on the planted line {tot['cell']} of {tot['planted']}" if tot['cite'] else ""))
    print(f"clean: flagged {tot['flag']} of {tot['clean']} (read each flag; a flag can be a real error the author made)")

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
