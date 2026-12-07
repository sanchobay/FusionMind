"""The four screens: slug -> render function (labels and order are in ui/page.py)."""

from __future__ import annotations

from dashboard.views import break_it, overview, results, tamper_check

RENDER = {
    "overview": overview.render,
    "break": break_it.render,
    "results": results.render,
    "tamper": tamper_check.render,
}
