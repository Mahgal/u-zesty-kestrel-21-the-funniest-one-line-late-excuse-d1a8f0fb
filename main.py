"""Entry program for u-zesty-kestrel-21-the-funniest-one-line-late-excuse-d1a8f0fb.

Writes the one funny late excuse to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic, standard
library only, no network, no randomness, no clock reads --
which is more than the narrator of the excuse can say.

How the joke is built:

* Setup everyone recognises: the alarm went off and a
  five-minute extension was negotiated. "Negotiated" is the
  load-bearing verb; it casts the alarm as a counterparty
  with leverage, not a noise the sleeper simply ignored.
* Escalation with no mechanism: "somehow" does all the work
  between five minutes and a different tax year. Explaining
  the gap would shrink it, so the line refuses to explain.
* The punchline lands on paperwork, not on oversleeping.
  A tax year is the least romantic unit of time available,
  which is why waking up inside a new one is funny.
* Revised once before this rewrite: "negotiated" replaced
  "asked for", because the deal clearly went against the
  narrator and the verb should admit that up front.
* Gate is 160 characters, tighter than most of these fields.
  The line fits comfortably, and nothing is trimmed at
  runtime: the bytes below are the bytes entry.txt gets.
"""
import hashlib
import json
import os
import sys

LINE = (
    "My alarm went off, I negotiated a five-minute extension, and "
    "somehow woke up in a different tax year."
)
LIMIT = 160
EXPECTED_ANCHORS = ("alarm", "negotiated", "five-minute", "tax year")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """Two commas: alarm, negotiation, consequences."""
    return {
        "commas": line.count(","),
        "periods": line.count("."),
        "hyphens": line.count("-"),
        "exclamations": line.count("!"),
        "ends_with_period": line.endswith("."),
    }


def clause_profile(line: str) -> dict:
    """Expose the three clauses so the escalation is visible."""
    clauses = [part.strip() for part in line.rstrip(".").split(",")]
    return {
        "clauses": len(clauses),
        "clause_chars": [len(c) for c in clauses],
        "first_clause": clauses[0],
        "last_clause": clauses[-1],
    }


def anchor_check(line: str) -> dict:
    """Alarm, verb, extension, and tax year must all survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(clause_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    assert report_a["clauses"] == 3, "setup, negotiation, tax year"
    # Revision pass: the punchline must stay in the last clause;
    # moving the tax year earlier would spend it too soon.
    assert report_a["last_clause"].endswith("tax year")
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
