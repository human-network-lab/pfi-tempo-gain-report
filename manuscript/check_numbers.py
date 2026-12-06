"""Check that the text of the report quotes no hand-typed result.

Usage: python3 check_numbers.py [--strict]  (`make check-numbers`)

Every decimal number in Results, Discussion and Methods must be a macro of
numbers.tex (make_numbers.py) or one of the design constants below, which the
study or the analysis sets rather than finds. With --strict, each macro of
numbers.tex must also be used, so the file holds no stale value. Integers are
not checked. Exits with 1 and lists the numbers when a check fails. Copied
from the lab's vr-flow-validation manuscript.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
FILES = [HERE / "sections" / f"{name}.tex" for name in ("results", "discussion", "methods")]

CONSTANTS = {
    "0.05",  # lowest frequency searched for the tempo peak (Hz); gain step
    "0.5",  # QC jump threshold (display units); OU time constant (s)
    "0.01",  # registered SPARC speed threshold (m/s), quoted in the deviations
    "0.08",  # simulated timing noise SD (s)
    "0.85",  # lowest simulated gain
    "1.20",  # highest simulated gain
    "0.02",  # slowest simulated tempo (Hz)
    "0.30",  # fastest simulated tempo (Hz)
    "3.12",  # Python version
}
DECIMAL = re.compile(r"(?<![\w.])\d+\.\d+(?![\w.])")
LAYOUT = re.compile(r"\d*\.\d+\\(?:textwidth|columnwidth|linewidth|textheight)")
COMMENT = re.compile(r"(?<!\\)%.*")
TBD = re.compile(r"\\tbd\{[^}]*\}", re.S)
MACRO_USE = re.compile(r"\\([A-Za-z]+)")


def hand_typed(text: str) -> list[tuple[int, str]]:
    """Decimal numbers outside comments, placeholders and layout lengths."""
    found = []
    for i, line in enumerate(text.splitlines(), 1):
        line = LAYOUT.sub("", COMMENT.sub("", line))
        found += [(i, m.group()) for m in DECIMAL.finditer(line) if m.group() not in CONSTANTS]
    return found


def main() -> None:
    strict = "--strict" in sys.argv
    problems = []
    used = set()
    for path in FILES:
        text = TBD.sub("", path.read_text())
        problems += [f"{path.relative_to(HERE)}:{i}: {n}" for i, n in hand_typed(text)]
        used |= set(MACRO_USE.findall(COMMENT.sub("", text)))
    defined = re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", (HERE / "numbers.tex").read_text())
    unused = [name for name in defined if name not in used]
    if strict:
        problems += [f"numbers.tex: \\{name} is not used in the text" for name in unused]
    if problems:
        print("Numbers to take from numbers.tex (make_numbers.py):\n" + "\n".join(problems))
        sys.exit(1)
    print(f"check_numbers: {len(defined)} values in numbers.tex, {len(unused)} not yet used, "
          "no hand-typed result")


if __name__ == "__main__":
    main()
