"""The judge: how a comparison of tuning methods is rigged, and how the protocol catches it.

Two parts, both new and both outside the core package (which is only read):

- :mod:`fusionmind_judge.cheats`: three ways to rig a comparison, on made-up data with
  a fixed seed, and what the project's rules do about each. A demonstration only.
- :mod:`fusionmind_judge.certificate`: a check certificate for a practice run of any
  tuner plugged in through :mod:`fusionmind_openbench`, and the tool that re-checks it.

Nothing here compares the project's two tuning methods, and nothing here is evidence.
"""

DEMO_LABEL = "demonstration · made-up data · not evidence"
