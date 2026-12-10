"""The lab's own fonts (dashboard/static/fonts/lab/): every file is there, each family has its OFL text."""

from __future__ import annotations

from pathlib import Path

from dashboard.ui import tokens

FONTS = Path(__file__).resolve().parents[1] / "static" / "fonts"


def test_every_font_file_of_the_tokens_exists():
    for _, file, _, _ in tokens.FONTS:
        assert (FONTS / file).is_file(), file


def test_the_lab_fonts_have_their_licence_beside_them():
    lab = [
        (family, file) for family, file, _, _ in tokens.FONTS if file.startswith("lab/")
    ]
    assert {family for family, _ in lab} == {"Gloock", "Work Sans"}
    for family, file in lab:
        licence = FONTS / "lab" / f"OFL-{family.replace(' ', '')}.txt"
        assert "SIL Open Font License" in licence.read_text(encoding="utf-8"), family
    assert {p.suffix for p in (FONTS / "lab").iterdir()} == {".ttf", ".txt"}
