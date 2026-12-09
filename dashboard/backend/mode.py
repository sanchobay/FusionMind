"""Which view the dashboard shows: the jury view (the default) or the developer view.

One switch, in one place. The jury view is what a visitor sees:

- the bench runs one controller at a time and offers two of them (the legacy
  controller and the visitor's own settings); it states what happened in that
  run and compares nothing; its one display is the scope and the gauge (no Mars
  example);
- there is no result screen, with or without a verified final-test run, and the
  status line always ends "experiments pending" (the delivery review, form 03).

The developer view keeps what the app had before: two channels on the bench,
the two search-tuned controllers of the practice data, the paired sentence and
the score table, the Mars example, and the result screen in every state (what
it shows is decided by the loader, ``backend/results.py``). It is reachable only by
setting the environment variable below before the app starts. It is for work on
the code, never for a visitor: on practice data a comparison of the two
searches would read as an answer to the research question.
"""

from __future__ import annotations

import os

ENV = "FM_DASHBOARD_MODE"
DEVELOPER = "developer"


def jury() -> bool:
    """True unless the developer view was asked for explicitly."""
    return os.environ.get(ENV, "").strip().lower() != DEVELOPER
