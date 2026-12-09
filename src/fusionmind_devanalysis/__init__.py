"""Dev-split analysis for the proposed ADR-007 Part B decision rule (WIS-19).

Everything here runs on the dev split or on synthetic numbers only. Its outputs are
"dev split · preliminary · not the preregistered test" and never evidence (ADR-007
Part A item 10). The package sits beside ``fusionmind`` so the frozen code path in
``src/fusionmind/protocol.py`` is unchanged.
"""

LABEL = "dev split · preliminary · not the preregistered test"
