"""Pure-Python dashboard backend.

Rules (spec §6, ADR-009 layering):
- no Streamlit import anywhere in this package;
- only public, read-only core APIs on the dev split (``DEV_SPLIT_ID``);
- never calls ``evaluator.evaluate``, ``provenance.write_run`` or
  ``provenance.verify_ancestry`` and never writes under ``results/`` or ``protocol/``;
- the only file writes are the tamper demo's temporary copies (deleted on exit).
"""
