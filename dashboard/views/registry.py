"""The screens: slug -> render function (labels, order and which are on offer: ui/page.py).

Every render function takes the view of the results loader, made once per page run in app.py.
"""

from __future__ import annotations

from dashboard.views import break_it, overview, results, tamper_check

RENDER = {
    "overview": overview.render,
    "break": break_it.render,
    "results": results.render,
    "tamper": tamper_check.render,
}
