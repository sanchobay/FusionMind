<!-- state: pending -->

## Slide 1
- FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration
- WISPO 2026 · team KAZ-WISPO-2026-0001
- A reduced-order, fusion-propulsion-inspired control and optimization study.
- what we built
- A fair, checkable comparison of two ways to tune a controller, built to catch cherry-picked results and edited files.
- Research prototype
- No fusion or plasma simulation
- Controller tuners implemented
- Experiments pending
- Kazakhstan · [school, city]

## Slide 2
- A tuning claim is easy to make look good
- four unfair ways to win
- More tries
- A test seen before
- The best of many runs
- An edited result file

## Slide 3
- Which search finds better controller settings?
- controller
- A PID controller: three settings
- Grid search
- Cross-entropy search
- Same number of tries. Judged on cases neither has seen.

## Slide 4
- One model, one feedback loop
- target
- controller
- limit + delay
- model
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
- schematic · not data
- B · cross-entropy search
- Keeps the best, looks around them
- schematic · not data
- Same tries
- Same inputs
- Same score

## Slide 6
- Rules before results
- today: written, not signed
- Fix the rules
- Tune both searches
- Fix the settings
- Test once, on unseen cases
- A procedure with teammate review, not a lock.

## Slide 7
- Three checks already work
- test suite
- 331
- automated tests pass
- file check
- 1
- added blank line is caught
- repeat check
- =
- synthetic runs repeat byte for byte, on one computer

## Slide 8
- Try to cheat
- saved practice run · demo copy
- changed
- file check
- Rejected
- The file no longer matches its fingerprint.
- Change one saved number
- The change is caught
- A demo copy. The real result files are not touched.

## Slide 9
- Where it stands today
- status
- Test bench built
- Rules written, not signed
- Final comparison not run
- limits
- One equation, no units
- No plasma, nozzle, heat
- Unseen cases: procedure, not a lock

## Slide 10
- What comes next
- the comparison
- Sign the rules
- Tune both searches, once
- Run the final test, once
- Report the outcome, whatever it is
- final test: [date from Sanzhar]
- after it · already started
- Plug in your own search
- A third search method
- A harder model
- exploratory · dev split · not evidence
- Thank you.
- Sanzhar Kuralbay · Yelzhan Turatbek · [name] · [name]
