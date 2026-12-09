Put the logo files here, named exactly:

- `event-logo.svg` or `event-logo.png` (WISPO 2026)
- `organizer-logo.svg` or `organizer-logo.png` (organizer)

SVG is preferred; PNG should be at least 1000 px wide. Then run, from `v4\poster\src`:

    python -P make_poster.py

The logo fits inside 84 x 60 mm in its slot; a file that is missing leaves the empty slot.
