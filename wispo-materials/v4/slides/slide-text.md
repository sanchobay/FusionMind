# On-screen text of the v4 slides (built from _tools/build_deck_v4.py)

## Slide 1
- FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration
- what we built
- A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.
- Research prototype · no fusion or plasma simulation · experiments pending
- Sanzhar Kuralbay · Turatbek Yelzhan · Mukhametkaliev Akhmad
- WISPO 2026 · team FusionMind · KAZ-WISPO-2026-0001 · Kazakhstan

## Slide 2
- A tuning claim is easy to make look good
- four unfair shortcuts, and our answer
- More tries
- Same budget for both
- A test seen before
- Separate unseen cases
- The best of many runs
- Every attempt logged
- An edited result file
- Files checked by fingerprint

## Slide 3
- What we want to find out
- research question
- Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen?
- the planned test
- The planned comparison asks whether cross-entropy search reduces tracking error enough to meet the preregistered decision rule, which also accounts for failures. The comparison is pending.

## Slide 4
- One model, one feedback loop
- target
- controller
- limit + delay
- model
- PID · 3 settings
- one equation
- output
- disturbance
- noise
- measurement
- No plasma, reactor or engine is simulated. All values are dimensionless.

## Slide 5
- Two searches, the same budget
- A · grid search
- Evenly spaced tries
- 16 tries · schematic · not data
- B · cross-entropy search
- Keeps the best, looks around them
- 16 tries · schematic · not data
- Same budget
- Same bounds
- Same cases
- Same score
- Budget: the number of simulator calls, the same for both searches.

## Slide 6
- Rules before results
- today: rules drafted, not yet frozen
- Freeze the rules
- Tune both searches
- Freeze the settings
- Test once, on unseen cases
- Then report the outcome, its uncertainty and every failure, whatever it shows.
- Every attempt is recorded. A procedure with teammate review, not a lock.

## Slide 7
- Paired cases, one score
- Pair
- Both tuned controllers run the same unseen case: same model, disturbance and noise.
- Score
- The total gap between target and true state over the whole run. Lower means less tracking error.
- Compare
- Cross-entropy minus grid, per case. Report the median difference, its bootstrap interval and all failures.
- IAE = dt × sum of |r[k] − y[k]|
- r target · y true state · dt time step
- The rule for reading the outcome is fixed before the test.

## Slide 8
- What the checks show
- tests
- 331
- automated tests passed; 42 earlier reference cases matched.
- exact repeat
- 3
- synthetic run pairs from 2 test setups matched byte for byte.
- one computer
- 1
- Mac and macOS build: the exact repeats ran on it.
- file check
- 1
- added newline in a saved-run copy: rejected. The unchanged copy: accepted.
- Other computers are not shown. Tests check the code, not the comparison.

## Slide 9
- Try to cheat
- our dashboard · practice data · demo copy
- Check an unchanged copy: it matches
- Add one newline to the episode file
- Rejected: the fingerprint does not match
- Restore the copy: it matches again
- Try it at our table.
- A demo copy of a saved practice run. The real files are only read.

## Slide 10
- Where it stands today
- status
- Simulator and PID built
- Both searches built
- Paired test harness built
- Engineering checks recorded
- Rules not frozen yet
- Final comparison pending
- limits
- One state, no units
- No plasma, reactor or engine
- No hardware data
- Exact repeats: one computer
- Unseen cases kept apart by a procedure, not a lock
- Physical modeling and hardware data are future work.

## Slide 11
- What comes next
- the comparison
- Freeze the rules
- Tune both searches, same budget
- Freeze the settings
- Run the unseen-case test once
- Report the outcome, whatever it shows
- possible use
- Teaching how to compare tuning methods fairly. Still to be evaluated.
- ask us about
- The feedback loop, the paired test or the file check.
- team FusionMind · KAZ-WISPO-2026-0001 · Kazakhstan
- Sanzhar Kuralbay Turatbek Yelzhan National School of Physics and Mathematics, Almaty scientific decisions
- Mukhametkaliev Akhmad Innoverse, Taldykorgan presentation, poster, pitch and exhibition materials
