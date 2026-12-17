#!/usr/bin/env python3
"""One three-word production outage alert with a parenthetical reason.

The field of 1,300+ entries is already a wall of rollback jokes,
decorative backups, Friday deploys, screaming pagers and green
dashboards lying about a dead prod. This entry goes to the one
document nobody in the field touched: the runbook. Every on-call
engineer has opened one mid-incident hoping for salvation and found
steps that amount to "panic, then find a braver human". The alert
states that plainly, and the parenthetical escalates it: step two
is not a fix, it is paging someone braver -- which is the most
honest incident procedure ever written down.
"""

import os
import sys

# (line, laugh, reason, freshness, shareability) -- scored 0..10
# against the judge's brief, in its order after on-subject form.
CANDIDATES = [
    (
        "Runbook Says Panic (step two is paging someone braver)",
        9, 9, 10, 9,
    ),
    (
        "Postmortem Already Written (just update the date and deploy)",
        8, 8, 9, 8,
    ),
    (
        "Handover Was Sprinting (pager received, context still running)",
        8, 9, 9, 7,
    ),
    (
        "Incident Bridge Full (everyone muted, nobody fixing)",
        7, 8, 8, 7,
    ),
    (
        "Typo Has Root (autocorrect promoted itself at 3 a.m.)",
        8, 7, 8, 7,
    ),
    (
        "Timezone Did It (prod quietly moved to yesterday)",
        7, 6, 8, 6,
    ),
    (
        "Standup Became Incident (someone said 'quick deploy' out loud)",
        7, 8, 7, 6,
    ),
]

WEIGHTS = (4, 3, 2, 2)  # laugh, reason, freshness, shareability


def gate_ok(line: str) -> bool:
    """Mirror the gate plus the form: UTF-8, 1..140 chars, one line,
    exactly three words before the parenthesis, reason in brackets."""
    if not (1 <= len(line) <= 140):
        return False
    if not line.strip() or "\n" in line or "\r" in line:
        return False
    line.encode("utf-8")
    head, sep, tail = line.partition(" (")
    if not sep or not tail.endswith(")"):
        return False
    if len(head.split()) != 3:
        return False
    return bool(tail[:-1].strip())


def score(candidate) -> int:
    return sum(w * s for w, s in zip(WEIGHTS, candidate[1:]))


def main() -> int:
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    entry = ranked[0][0]
    assert gate_ok(entry), "winning line fails the gate"

    # Write the entry FIRST, before any audit output.
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(entry + "\n")

    print(f"wrote {out_path} ({len(entry)} chars)")
    print(entry)
    print("\ncandidate audit (laugh/reason/freshness/shareability):")
    for cand in ranked:
        print(f"  {score(cand):3d}  {cand[1:]}  gate={gate_ok(cand[0])}  {cand[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
