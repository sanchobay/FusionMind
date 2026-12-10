# Result page: template and ready wording (EN / RU)

Written 2026-12-10. **No result is filled in here.** The final protected run has not been run.
Fill the template only from the committed results (TRD §7.6 step 5, the results commit), never from memory,
a screenshot or a dev run. Until then the only valid state is "Not run yet" (§4.5).

The same block is on the QR site: `wispo-materials/v4/_tools/build_site.py`, constant `RESULT` (§5).

## 1. Placeholders and where each value comes from

The values are written by `python -m fusionmind.cli evaluate --split test` (a protected, human-only operation) into
`results/tier1-v1/test/<run_id>/summary.json`. Take the primary comparison: the entry of `comparisons` with
`block == "E-P"` and `contrast == ["C", "B2"]`, then its `metrics.iae`.

| Placeholder | Meaning | Source |
|---|---|---|
| `{OUTCOME}` | the outcome, verbatim, one of the lines in §3 | rule applied to the numbers below (`fusionmind_devanalysis.decision.decide`) |
| `{L}`, `{U}` | 95% interval of the lower median of the paired differences C − B2 in IAE | `metrics.iae.ci95` = `[L, U]`; `"-unbounded"`/`"+unbounded"` stay as words |
| `{MEDIAN}` | lower median of C − B2 (optional, for the details line) | `metrics.iae.median_delta` |
| `{N}` | paired cases | `metrics.iae.n` (planned 400) |
| `{c}` | cases where only C failed | `metrics.iae.failures.left_only_failed` |
| `{b}` | cases where only B2 failed | `metrics.iae.failures.right_only_failed` |
| `{j}` | cases where both failed | `metrics.iae.failures.both_failed` |
| `{RUN_ID}` | run ID | the folder name `results/tier1-v1/test/<run_id>/` and `ATTEMPTS.jsonl` (`completed` record) |
| `{DATE}` | date of the run (YYYY-MM-DD, Asia/Almaty) | `manifest.json` of the run |
| `{COMMIT_URL}` | link to the results commit | `https://github.com/sanchobay/FusionMind/commit/<sha>` of the results commit |
| `{RULE}` | number of the rule that fired (1–6) | `decide(...).rule` |

Decision settings used below are the **proposed** ADR-007 Part B values (`docs/ADR-007.md`, "Exact outcome rule"):
margin ±0.5 IAE, failure cap 20 of 400 (inclusive), 9,999 paired bootstrap replicates, seed 20261203.
If the frozen preregistration (G2) differs, use the frozen values and change this page first.

To get `{OUTCOME}` and `{RULE}` from the numbers (repository venv, read-only, no protected data needed):

```bash
python -c "from fusionmind_devanalysis.decision import decide; d = decide({L}, {U}, c_only={c}, b_only={b}, both={j}, n={N}); print(d.rule, d.outcome, '|', d.reason)"
```

## 2. The template

### English

> **Final comparison (tracking, C − B2): {OUTCOME_EN}**
> {SENTENCE_EN}
> 95% interval of the median difference in IAE (C minus B2): [{L}, {U}]; practical margin ±0.5.
> Failures: C only {c}, B2 only {b}, both {j} (of {N} paired cases; cap 20 per method).
> Run {RUN_ID}, {DATE}. Results commit: {COMMIT_URL}.
> One protected run on a dimensionless one-equation test bench; it says nothing about fusion hardware.

### Русский

> **Итоговое сравнение (слежение, C − B2): {OUTCOME_RU}**
> {SENTENCE_RU}
> 95%-интервал медианы разности IAE (C минус B2): [{L}, {U}]; практический порог ±0,5.
> Отказы: только C — {c}, только B2 — {b}, оба — {j} (из {N} парных случаев; предел 20 на метод).
> Прогон {RUN_ID}, {DATE}. Коммит результатов: {COMMIT_URL}.
> Один защищённый прогон на безразмерном стенде из одного уравнения; о термоядерной технике он ничего не говорит.

Lower IAE is better tracking, so a negative difference C − B2 favours C (the cross-entropy search).

## 3. Outcome lines for each rule

Rule text is quoted from `docs/ADR-007.md` (proposal of 7–8 December). `outcome` is the string that
`fusionmind_devanalysis.decision` returns. Use `{OUTCOME_*}` and `{SENTENCE_*}` exactly as written.

### 3.1 Rule 3: C practically superior
- ADR-007: "If U < −0.5 and c ≤ b, C is practically superior." · `outcome = "cross-entropy better"`
- `{OUTCOME_EN}`: **C is practically superior in tracking.**
- `{SENTENCE_EN}`: The cross-entropy search (C) gave lower tracking error than the equal-budget grid search (B2) by more than the practical margin, and C had no more exclusive failures than B2.
- `{OUTCOME_RU}`: **C практически превосходит B2 по слежению.**
- `{SENTENCE_RU}`: Поиск перекрёстной энтропии (C) дал меньшую ошибку слежения, чем сеточный поиск с тем же бюджетом (B2), больше чем на практический порог, и отказов только у C было не больше, чем только у B2.
- Not to say: "AI controls fusion", "C is always better", "C is better on real engines".

### 3.2 Rule 4: B2 practically superior
- ADR-007: "If L > +0.5 and b ≤ c, B2 is practically superior." · `outcome = "grid better"`
- `{OUTCOME_EN}`: **B2 is practically superior in tracking.**
- `{SENTENCE_EN}`: The equal-budget grid search (B2) gave lower tracking error than the cross-entropy search (C) by more than the practical margin, and B2 had no more exclusive failures than C. The hypothesis that C improves tracking is not supported.
- `{OUTCOME_RU}`: **B2 практически превосходит C по слежению.**
- `{SENTENCE_RU}`: Сеточный поиск с тем же бюджетом (B2) дал меньшую ошибку слежения, чем поиск перекрёстной энтропии (C), больше чем на практический порог, и отказов только у B2 было не больше, чем только у C. Гипотеза, что C улучшает слежение, не подтвердилась.

### 3.3 Rule 5: practical equivalence in tracking
- ADR-007: "If L > −0.5 and U < +0.5, practical equivalence in tracking under the proposed rule." · `outcome = "no practical difference"`
- `{OUTCOME_EN}`: **Practical equivalence in tracking.**
- `{SENTENCE_EN}`: The whole 95% interval lies inside ±0.5 IAE: under the preregistered rule the difference between C and B2 is too small to matter. The hypothesis that C improves tracking by a practically important amount is not supported.
- `{OUTCOME_RU}`: **Практическая эквивалентность по слежению.**
- `{SENTENCE_RU}`: Весь 95%-интервал лежит внутри ±0,5 IAE: по заранее зарегистрированному правилу разница между C и B2 слишком мала, чтобы иметь значение. Гипотеза, что C заметно улучшает слежение, не подтвердилась.
- Not to say: "the methods are identical", "both are equally good everywhere".

### 3.4 Rule 1: inconclusive, too many failures
- ADR-007: "If c+j > 20 or b+j > 20 of 400, report inconclusive for tracking and name the controller(s) that exceeded the 5% cap." · `outcome = "unclear"`, `rule = 1`
- `{OUTCOME_EN}`: **Inconclusive for tracking: {CONTROLLERS} exceeded the 5% failure cap.**
- `{SENTENCE_EN}`: More than 20 of 400 cases failed for {CONTROLLERS}, so by the preregistered rule no tracking claim is made. All outputs and failure diagnostics are kept.
- `{OUTCOME_RU}`: **Нет вывода по слежению: {CONTROLLERS} превысил(и) предел отказов 5%.**
- `{SENTENCE_RU}`: У {CONTROLLERS} отказали больше 20 из 400 случаев, поэтому по заранее зарегистрированному правилу вывод о слежении не делается. Все выходные файлы и диагностика отказов сохранены.
- `{CONTROLLERS}`: "C", "B2" or "C and B2" (`decide(...).over_cap`: "cross-entropy" = C, "grid" = B2).

### 3.5 Rule 2: inconclusive, interval not bounded
- ADR-007: "Otherwise, a missing or unbounded L or U is inconclusive." · `outcome = "unclear"`, `rule = 2`
- `{OUTCOME_EN}`: **Inconclusive for tracking: the interval is not bounded.**
- `{SENTENCE_EN}`: An end of the 95% interval is missing or unbounded (failures push it to infinity), so the rule cannot place it against the margin.
- `{OUTCOME_RU}`: **Нет вывода по слежению: интервал не ограничен.**
- `{SENTENCE_RU}`: Один из концов 95%-интервала отсутствует или уходит в бесконечность из-за отказов, поэтому правило не может сравнить его с порогом.

### 3.6 Rule 6: inconclusive, interval reaches or crosses a margin
- ADR-007: "Otherwise inconclusive. This includes either endpoint exactly on a margin…" · `outcome = "unclear"`, `rule = 6`, reason "the interval reaches or crosses a margin"
- `{OUTCOME_EN}`: **Inconclusive for tracking.**
- `{SENTENCE_EN}`: The 95% interval reaches or crosses the ±0.5 margin, so the data neither show a practically important difference nor rule one out.
- `{OUTCOME_RU}`: **Нет вывода по слежению.**
- `{SENTENCE_RU}`: 95%-интервал касается порога ±0,5 или пересекает его: данные не показывают практически важной разницы, но и не исключают её.

### 3.7 Rule 6: inconclusive, apparent winner has more failures
- ADR-007: "…and a strict superiority interval whose apparent winner has more exclusive failures." · `outcome = "unclear"`, `rule = 6`, reason "the interval favours the controller with more failures"
- `{OUTCOME_EN}`: **Inconclusive for tracking: the method ahead on error failed more often.**
- `{SENTENCE_EN}`: The interval is beyond the margin, but the method it favours had more cases where only it failed ({c} for C, {b} for B2). The rule does not let lower error outweigh more failures.
- `{OUTCOME_RU}`: **Нет вывода по слежению: метод с меньшей ошибкой чаще отказывал.**
- `{SENTENCE_RU}`: Интервал за порогом, но у метода, в пользу которого он говорит, было больше случаев, где отказал только он (C — {c}, B2 — {b}). Правило не позволяет меньшей ошибке перевесить лишние отказы.

## 4. The run is not finished

Use one of these until the results commit exists. Do not show partial numbers, a dev number or a guess.

### 4.1 Not run yet (the state on 10 December 2026)
- EN: **Final comparison: not run yet.** The rules are drafted, not frozen. The outcome will be posted here whatever it shows: C ahead, B2 ahead, no practical difference, or no conclusion.
- RU: **Итоговое сравнение: ещё не проводилось.** Правила написаны, но не заморожены. Исход появится здесь, каким бы он ни был: впереди C, впереди B2, практической разницы нет или вывода нет.

### 4.2 Rules frozen, run not finished
- EN: **Final comparison: rules frozen, run in progress.** Nothing is shown until the results are committed. The outcome will be posted whatever it shows.
- RU: **Итоговое сравнение: правила заморожены, прогон идёт.** Пока результаты не закоммичены, ничего не показываем. Исход опубликуем, каким бы он ни был.

### 4.3 Run interrupted or repeated
- EN: **Final comparison: the run was interrupted.** Every attempt is recorded and disclosed. A repeat needs a recorded deviation.
- RU: **Итоговое сравнение: прогон прерван.** Каждая попытка записана и будет раскрыта. Повтор возможен только с записанным отклонением от протокола.

## 5. The QR site

`wispo-materials/v4/_tools/build_site.py`:
- `RESULT = None` shows §4.1 (today).
- After the results commit, set `RESULT` to the numbers from §1 (the comment above `RESULT` shows the fields) and rebuild.
  The builder recomputes the outcome from L, U, c, b, j and N with `fusionmind_devanalysis.decision.decide` and stops
  if it disagrees with the `outcome` you typed, so a typo cannot reach the page.
- While the code is private (`CODE_OPEN = False`) the commit is shown as text, not as a link.
- Rebuild, check, then deploy (deploying is a human step).

## 6. Checklist before publishing a result

1. The results commit is on `main`, `ATTEMPTS.jsonl` has exactly one `completed` attempt (or the deviation is disclosed).
2. `{L}`, `{U}`, `{c}`, `{b}`, `{j}`, `{N}` are copied from `summary.json`, not retyped from a screen.
3. `decide(...)` gives the same outcome and rule as the line you chose in §3.
4. The same wording is used on the poster, the slides, the QR site and in the answers at the stand.
5. A second person checked steps 2–4 (ADR-012).
