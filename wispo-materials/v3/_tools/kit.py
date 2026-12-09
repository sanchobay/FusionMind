"""Shared helpers of the v3 presentation kit (standard library only).

One place for:
- the state of the kit: "pending" (no final test yet) or one of four outcomes;
- the fill-in file result-slots/RESULT.toml and its checks;
- the team's outcome rule (proposal of 2 December 2026; check it against the signed rules);
- the small template language used by the speech, the answers, the handout and the paper.

Template language (whole lines, as HTML comments, so a template still reads as Markdown):
    <!-- if: pending -->            shown only while there is no result
    <!-- if: result -->             shown for any of the four outcomes
    <!-- if: ce-better grid-better -->   shown for the named outcomes
    <!-- end -->
Blocks may be nested. Placeholders in square brackets are replaced by numbers:
    [n cases] [IAE diff] [CI low] [CI high] [failures C] [failures B]
    [only C failed] [only B failed] [both failed] [date of test] [run id]
    [margin] [failure cap] [unclear reason]
C is cross-entropy search and B is the equal-budget grid search (the names used in
the rule text); the public wording never shows these letters.
"""

from __future__ import annotations

import math
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

OUTCOMES = ("ce-better", "grid-better", "no-difference", "unclear")
STATES = ("pending", *OUTCOMES)
STATE_TITLES = {
    "pending": "No result yet",
    "ce-better": "Cross-entropy search better",
    "grid-better": "Grid search better",
    "no-difference": "No practical difference",
    "unclear": "Unclear",
}
# The sentences are shared word for word with the dashboard branch feature/jury-mode.
OUTCOME_SENTENCES = {
    "ce-better": "Cross-entropy search gave lower tracking error than the equal-budget grid search.",
    "grid-better": "The equal-budget grid search gave lower tracking error than cross-entropy search.",
    "no-difference": "No practical difference in tracking error between the two searches.",
    "unclear": "The test does not settle the question.",
}
RESULT_LINE = "One final test, on unseen cases. Tracking error only."
STATUS_PENDING = (
    "Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending"
)
STATUS_RESULT = (
    "Research prototype · no fusion or plasma simulation · "
    "controller tuners implemented and evaluated on unseen cases"
)
PLACEHOLDERS = (
    "[n cases]", "[IAE diff]", "[CI low]", "[CI high]", "[failures C]", "[failures B]",
    "[only C failed]", "[only B failed]", "[both failed]", "[date of test]", "[run id]",
    "[margin]", "[failure cap]", "[unclear reason]",
)
UNCLEAR_REASONS = {
    "cap-both": "Too many runs failed for both searches.",
    "cap-c": "Too many runs failed for cross-entropy search.",
    "cap-b": "Too many runs failed for the grid search.",
    "unbounded": "The 95% interval has no finite end.",
    "crosses": "The 95% interval crosses the margin for a practical difference.",
    "more-failures": "The search with the lower error also failed alone more often.",
}


class ResultError(ValueError):
    """The fill-in file is incomplete or inconsistent."""


@dataclass(frozen=True)
class State:
    """What the kit shows. `values` maps each placeholder to its display text."""

    outcome: str = "pending"
    values: dict[str, str] = field(default_factory=dict)
    rule_step: int = 0
    note: str = ""

    @property
    def has_result(self) -> bool:
        return self.outcome != "pending"

    @property
    def sentence(self) -> str:
        return OUTCOME_SENTENCES.get(self.outcome, "")

    @property
    def status_line(self) -> str:
        return STATUS_RESULT if self.has_result else STATUS_PENDING

    def tags(self) -> set[str]:
        return {self.outcome, "result"} if self.has_result else {"pending"}

    def get(self, placeholder: str) -> str:
        return self.values.get(placeholder, placeholder)


def preview_state(outcome: str) -> State:
    """A state whose numbers are the placeholders themselves (for the side-by-side slots)."""
    if outcome == "pending":
        return State()
    if outcome not in OUTCOMES:
        raise ResultError(f"unknown outcome: {outcome}")
    return State(outcome=outcome, values={p: p for p in PLACEHOLDERS}, note="placeholders")


# ---------------------------------------------------------------- numbers
MINUS = "−"


def _to_number(value, name: str) -> float | None:
    """A number, +/-infinity for an unbounded end, or None when missing."""
    if isinstance(value, bool):
        raise ResultError(f"{name}: a number is expected")
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(MINUS, "-").replace(",", ".")
    if text == "":
        return None
    low = text.lower()
    if low in ("-unbounded", "-inf", "-infinity"):
        return -math.inf
    if low in ("+unbounded", "unbounded", "+inf", "inf", "+infinity", "infinity"):
        return math.inf
    try:
        return float(text)
    except ValueError:
        raise ResultError(f"{name}: cannot read {value!r} as a number") from None


def _show(value, number: float | None) -> str:
    """Display text: a string is kept as typed, a number is rounded to 3 decimals."""
    if number is None:
        return "missing"
    if math.isinf(number):
        return "no lower end" if number < 0 else "no upper end"
    if isinstance(value, str):
        text = value.strip().replace(",", ".")
    else:
        text = f"{number:.3f}".rstrip("0").rstrip(".")
        if text in ("-0", ""):
            text = "0"
    return text.replace("-", MINUS)


def _count(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ResultError(f"{name}: a whole number, zero or more, is expected")
    return value


# ---------------------------------------------------------------- the outcome rule
def apply_rule(
    n: int, low: float | None, high: float | None, only_c: int, only_b: int, both: int,
    margin: float = 0.5, cap_fraction: float = 0.05,
) -> tuple[str, int, str]:
    """The team's rule, tested in this order. Returns (outcome, step, reason key).

    Source: the rule proposal of 2 December 2026, package file
    05-G2-team-only/Recovered-approval-and-C20-attestation.txt, lines 21-32.
    The difference is cross-entropy minus grid, so a negative value favours cross-entropy.
    """
    cap = cap_fraction * n
    over_c, over_b = only_c + both > cap, only_b + both > cap
    if over_c or over_b:
        return "unclear", 1, "cap-both" if over_c and over_b else ("cap-c" if over_c else "cap-b")
    if low is None or high is None or math.isinf(low) or math.isinf(high) or math.isnan(low) or math.isnan(high):
        return "unclear", 2, "unbounded"
    if high < -margin and only_c <= only_b:
        return "ce-better", 3, ""
    if low > margin and only_b <= only_c:
        return "grid-better", 4, ""
    if low > -margin and high < margin:
        return "no-difference", 5, ""
    if (high < -margin and only_c > only_b) or (low > margin and only_b > only_c):
        return "unclear", 6, "more-failures"
    return "unclear", 6, "crosses"


def load_result(path: Path, accept_stated_outcome: bool = False) -> State:
    """Read RESULT.toml. Returns the pending state while `done = false`."""
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    test = data.get("final_test", {})
    if not test.get("done", False):
        return State()
    numbers = data.get("numbers", {})
    rule = data.get("rule", {})
    problems: list[str] = []
    for key in ("date", "run_id", "verified_by"):
        if not str(test.get(key, "")).strip():
            problems.append(f"final_test.{key} is empty")
    if test.get("rules_signed_before_test") is not True:
        problems.append(
            "final_test.rules_signed_before_test is not true: a result may be shown only if the rules "
            "were signed before tuning and testing"
        )
    if problems:
        raise ResultError("; ".join(problems))
    n = _count(numbers.get("n_cases"), "numbers.n_cases")
    if n == 0:
        raise ResultError("numbers.n_cases is 0")
    only_c = _count(numbers.get("only_c_failed"), "numbers.only_c_failed")
    only_b = _count(numbers.get("only_b_failed"), "numbers.only_b_failed")
    both = _count(numbers.get("both_failed"), "numbers.both_failed")
    if only_c + only_b + both > n:
        raise ResultError("the failure counts add up to more than n_cases")
    omitted = _count(numbers.get("omitted_na", 0), "numbers.omitted_na")
    if omitted and not accept_stated_outcome:
        raise ResultError(
            f"numbers.omitted_na is {omitted}: the rule proposal expects no omitted cases "
            "(package file 05-G2-team-only/Recovered-approval-and-C20-attestation.txt, line 32). "
            "The team decides what to do; after that, run again with -AcceptStatedOutcome."
        )
    diff = _to_number(numbers.get("iae_diff", ""), "numbers.iae_diff")
    low = _to_number(numbers.get("ci_low", ""), "numbers.ci_low")
    high = _to_number(numbers.get("ci_high", ""), "numbers.ci_high")
    if diff is None:
        raise ResultError("numbers.iae_diff is empty")
    if low is not None and high is not None and low > high:
        raise ResultError("numbers.ci_low is above numbers.ci_high")
    margin = float(rule.get("margin", 0.5))
    cap_fraction = float(rule.get("failure_cap_fraction", 0.05))
    outcome, step, reason = apply_rule(n, low, high, only_c, only_b, both, margin, cap_fraction)
    stated = str(rule.get("outcome", "")).strip()
    if stated not in OUTCOMES:
        raise ResultError(f"rule.outcome must be one of {', '.join(OUTCOMES)}; it is {stated!r}")
    note = f"rule step {step}"
    if stated != outcome:
        message = (
            f"the numbers give '{outcome}' by the rule proposal of 2 December 2026 (step {step}), "
            f"but rule.outcome says '{stated}'"
        )
        if not accept_stated_outcome:
            raise ResultError(
                message + ". Check the numbers. If the signed rules differ from the proposal, "
                "run again with -AcceptStatedOutcome."
            )
        note = "stated outcome kept; " + message
        outcome, reason = stated, (reason if stated == "unclear" else "")
    cap = cap_fraction * n
    values = {
        "[n cases]": str(n),
        "[IAE diff]": _show(numbers.get("iae_diff"), diff),
        "[CI low]": _show(numbers.get("ci_low"), low),
        "[CI high]": _show(numbers.get("ci_high"), high),
        "[failures C]": str(only_c + both),
        "[failures B]": str(only_b + both),
        "[only C failed]": str(only_c),
        "[only B failed]": str(only_b),
        "[both failed]": str(both),
        "[date of test]": str(test["date"]).strip(),
        "[run id]": str(test["run_id"]).strip(),
        "[margin]": _show(margin, margin),
        "[failure cap]": _show(cap, cap),
        "[unclear reason]": UNCLEAR_REASONS.get(reason, UNCLEAR_REASONS["crosses"]) if outcome == "unclear" else "",
    }
    return State(outcome=outcome, values=values, rule_step=step, note=note)


def state_from_arg(arg: str, accept_stated_outcome: bool = False) -> State:
    """`pending`, `preview:<outcome>` or the path of a RESULT.toml."""
    if arg == "pending":
        return State()
    if arg.startswith("preview:"):
        return preview_state(arg.split(":", 1)[1])
    return load_result(Path(arg), accept_stated_outcome)


# ---------------------------------------------------------------- templates
_IF = re.compile(r"^\s*<!--\s*if:\s*([a-z\- ]+?)\s*-->\s*$")
_END = re.compile(r"^\s*<!--\s*end\s*-->\s*$")


def fill(text: str, state: State) -> str:
    for placeholder in PLACEHOLDERS:
        if placeholder in text:
            text = text.replace(placeholder, state.get(placeholder))
    return text


def render(template: str, state: State) -> str:
    """Keep the lines whose enclosing blocks match the state; fill the placeholders."""
    tags = state.tags()
    stack: list[bool] = []
    out: list[str] = []
    for number, line in enumerate(template.splitlines(), start=1):
        match = _IF.match(line)
        if match:
            names = set(match.group(1).split())
            unknown = names - set(STATES) - {"result"}
            if unknown:
                raise ResultError(f"template line {number}: unknown block name {sorted(unknown)}")
            stack.append(bool(names & tags))
            continue
        if _END.match(line):
            if not stack:
                raise ResultError(f"template line {number}: 'end' without 'if'")
            stack.pop()
            continue
        if all(stack):
            out.append(line)
    if stack:
        raise ResultError("template: a block is not closed")
    text = fill("\n".join(out), state)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip("\n") + "\n"


def slot_regions(template: str) -> list[tuple[str, dict[str, str]]]:
    """The places where the text depends on the result.

    Returns (heading above the place, {state: text shown}) for every top-level run of
    blocks, with the placeholders left in.
    """
    lines = template.splitlines()
    regions: list[tuple[str, dict[str, str]]] = []
    heading = "(start)"
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("#"):
            heading = line.lstrip("# ").strip()
        if not _IF.match(line):
            i += 1
            continue
        # a run of top-level blocks, possibly separated by blank lines
        start = i
        depth = 0
        end = i
        while i < len(lines):
            if _IF.match(lines[i]):
                depth += 1
            elif _END.match(lines[i]):
                depth -= 1
                if depth == 0:
                    end = i
                    j = i + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    if j < len(lines) and _IF.match(lines[j]):
                        i = j
                        continue
                    break
            i += 1
        chunk = "\n".join(lines[start : end + 1])
        shown = {}
        for name in STATES:
            text = render(chunk, preview_state(name)).strip()
            shown[name] = text
        regions.append((heading, shown))
        i = end + 1
    return regions
