# Fonts used by the FusionMind A0 poster

Final poster (`poster.html` → `FusionMind-WISPO2026-poster-A0.pdf`): **two families**, all embedded in the PDF as TrueType subsets.

| Family | Files used | Role | Source | Licence |
|---|---|---|---|---|
| Instrument Sans | Regular, Bold, Italic | all text | `v4\poster-brief\inputs\06-fonts\` (unchanged copies) | SIL Open Font License 1.1, © 2022 The Instrument Sans Project Authors. Full text: `InstrumentSans-OFL.txt` in this folder (copied unchanged from `sanzhar-2026-12-08b\…\_shared-assets\fonts\`) |
| KaTeX (math) | KaTeX_Main-Regular, KaTeX_Math-Italic, KaTeX_Size2-Regular, KaTeX_Typewriter-Regular | equations, variables, α, ∑, ≤, ≥, revision hash | KaTeX 0.16.21 as shipped with VS Code: `%LOCALAPPDATA%\Programs\Microsoft VS Code\c4453f8ea4\resources\app\extensions\markdown-language-features\markdown-editor-out\KaTeX_*-<hash>.ttf` (only the hash suffix was removed from the names) | MIT, listed as "katex 0.16.21 - MIT, https://katex.org/" in VS Code's `ThirdPartyNotices.txt` (© Khan Academy, © 2013 MathJax Project and other contributors) |

Why KaTeX and not a third face from `06-fonts`: the faces in `06-fonts` have no math italic and lack the glyphs the equations need (α, ∑ with limits, ≤, ≥, true minus). KaTeX gives typeset formulas (italic variables, upright operators, sub- and superscripts), as the brief asks, while the poster stays at two families.

Also in this folder, not used by the final poster:

- Barlow Regular, Medium, SemiBold: used only by the thumbnail sketches (`sketch-*.html`); copied from `06-fonts`; SIL Open Font License 1.1.
- KaTeX_AMS-Regular, KaTeX_Main-Bold, KaTeX_Main-Italic, KaTeX_Size1-Regular: copied with the set; not referenced by `poster.html` (KaTeX_Size1 is declared for inline sums but none occur).

Check: `checks\pdf-structure.txt` lists the seven embedded font programs (`/FontFile2`), no Type 3 fonts.
