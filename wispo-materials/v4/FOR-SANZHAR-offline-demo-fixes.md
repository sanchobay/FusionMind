# Offline demo: text fixes before WISPO

For Sanzhar, 8 December 2026. File checked: `WISPO-December-08-baseline\02-Offline-demo\Open-offline-demo.html`
(your package, read only; nothing in it was changed). Line numbers are the file's own. Items 1 to 4 should be fixed
before a jury sees the page; items 5 to 7 are smaller and optional. The proposed wording follows the dashboard's jury
view, so the page and the dashboard would say the same thing.

1. **Line 32, "Same-host replay" panel:** "Both teammates agreed to the proposed same-host rule change."
   - Wrong: the team is three people; "both" says two. A jury also has no use for who agreed to what inside the team.
   - Replace with: "The team agreed to limit the exact-repeat rule to one computer; the change is not yet written into
     the project's rules." Use "The team" only if all three agreed; otherwise delete the sentence.

2. **Line 32, same panel:** "Formal repository adoption and separate G2 and G4-I sign-offs remain pending."
   - Wrong: G2 and G4-I are internal codes; a jury cannot read them.
   - Replace with: "The rules for the final comparison are not yet signed, and each team member's decision on this demo
     is still pending." (If you take item 1, "Formal repository adoption" is already covered there.)

3. **Line 29, "File change check" panel:** "The verifier compares the SHA-256 file fingerprint with a value in a trusted
   manifest."
   - Wrong: "trusted" says the stored fingerprints cannot be changed. Anyone who can edit the files can also rewrite the
     fingerprints, and the materials say so (the dashboard states this limit on its "Try to cheat" screen).
   - Replace with: "The check compares each file's SHA-256 fingerprint with the one saved with the run. Rewriting the
     fingerprints as well would pass this check; the project's change history, which a person checks, would still show
     the edit."

4. **Line 23, menu key:** "Same-host replay"; **line 30, panel heading:** "Same-host synthetic repeatability".
   - Wrong: "replay" is the name of a protected project command, and the dashboard's jury view no longer uses the word;
     "same-host" is a term a jury does not know.
   - Replace with: key "Exact repeats on one computer"; heading "Exact repeats on one computer (test runs)".
     The `data-show="replay"` and `id="replay"` names are not on screen and can stay.

5. **Line 33, footer:** "The held-out comparison is pending."
   - Wrong: "held-out" is jargon; the question at the top already says "cases they have not seen".
   - Replace with: "The final comparison on unseen cases has not been run." (the dashboard's Overview says "Final
     comparison not run").

6. **Lines 28 to 29, the two output lines:** "copy unchanged: exit=0 Internal payload hashes and summary verified." and
   "DEV copy edited: exit=2 payload hash mismatch: episodes.csv"
   - Wrong: nothing is untrue, but "exit=0", "payload hash" and "DEV" are program terms.
   - Optional: keep the output and put one plain line above it: "Unchanged copy: accepted. Edited copy: rejected, the
     fingerprint of episodes.csv does not match."

7. **Line 18, header:** the page has no main line.
   - Optional: add the team's main line under the heading, word for word, as on the slides and the dashboard:
     "A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model."

Checked and fine as they are: the status line (line 18) matches the dashboard word for word; the question is phrased as
a question, not a result; there is no winner, no comparative number and no "thrust"; both pictures (`legacy-step.png`,
`legacy-disturbance.png`) have dimensionless axes and carry "legacy demo · illustrative · not evidence".

If `Demo-fallback.pdf` and `Recorded-fallback.mp4` were made from this page, they show the old text and need to be made
again after the fix.
