# Что закоммитить и как (WIS-13)

Я создал три ветки и три рабочие копии и менял файлы только в них. В git я ничего не записывал: ни `git add`, ни commit, ни push, ни pull request. Это делаешь ты, командами ниже. Папка `C:\Projects\FusionMind` осталась на ветке `feature/m6-dashboard`, как была.

Каждая команда стоит в своём блоке. Выполняй их по порядку внутри одной ветки.

| Ветка | От чего | Что в ней | Состояние |
|---|---|---|---|
| `feature/exploratory-tuners` | `origin/main` (`6de9fde`) | пробный третий поиск и две модели сложнее | готова, проверена мной |
| `feature/open-benchmark` | `origin/main` (`6de9fde`) | открытый стенд: «подключи свой метод» | готова, проверена мной |
| `feature/jury-mode` | `feature/m6-dashboard` (`eb1f04e`), не `main` | режим для жюри в дашборде, экран «Try to cheat» | готова; тесты дашборда и ruff проверены мной, весь набор тестов и экраны проверил помощник (журналы я прочитал) |

## Что нужно знать до коммитов

1. **Почему новый код лежит рядом, а не в `src/fusionmind/`.** В `src/fusionmind/protocol.py:25` записано, какой код «заморожен» после подписания правил: `("src/fusionmind", "pyproject.toml", "requirements-lock.txt")`. Любой новый файл внутри `src/fusionmind/` после этого остановил бы защищённые запуски Санжара. Поэтому оба новых пакета лежат рядом: `src/fusionmind_exploratory/` и `src/fusionmind_openbench/`. `pyproject.toml` менять не пришлось: он сам находит все пакеты в `src` (`[tool.setuptools.packages.find] where = ["src"]`). Новых зависимостей нет, `requirements-lock.txt` не тронут.
2. **Две новые ветки независимы.** Обе отходят от `origin/main` и не импортируют друг друга. Сливать можно в любом порядке. Когда обе будут в `main`, пробный поиск подключается к стенду одной строкой: `register(BayesSearch)`. Вместе их пока никто не запускал.
3. **Ветка для жюри отходит от `feature/m6-dashboard`**, а та отстаёт от `main` на 7 коммитов. Pull request для неё открывай в `feature/m6-dashboard` или в `main` после того, как туда попадёт сам дашборд. Что из этого следует для экрана результата, написано в разделе 3.
4. **Сейчас «защищённый период» (7–9 декабря, правило 13 в `AGENTS.md`).** Работа сделана по твоему заданию; одобрение Санжара записано с твоих слов. Добавление нового кода в список разрешённого на эти дни не входит, из запрещённого ничего не сделано: нет запусков настройки и теста, не тронуты `results/`, `protocol/`, замороженные конфигурации и ядро. Когда сливать ветки, до финального теста или после, решают люди. Мой совет: после теста, чтобы ничего не менялось вокруг него.
5. **Существующие тесты не менялись, не пропускались и не ослаблялись** (правило 5).
6. **Источник для байесовского поиска в коде не указан**: в README и в JSON стоит `[reference to be added by the paper author]`. По правилу 7 источник вносит человек через `docs/citations.toml`. Проверенные записи есть в `v3\paper\references-verified.md`.
7. **При `git add` git может написать `LF will be replaced by CRLF the next time Git touches it`.** Это не ошибка: у тебя включён `core.autocrlf`, в репозиторий файлы попадут с LF, как и остальные.

## 1. `feature/exploratory-tuners`

- От: `origin/main`, коммит `6de9fde`.
- Файлы (9 новых, изменённых нет): `src/fusionmind_exploratory/` (`README.md`, `__init__.py`, `__main__.py`, `bayes.py`, `illustrate.py`, `plants.py`), `tests/test_exploratory_bayes.py`, `tests/test_exploratory_illustration.py`, `tests/test_exploratory_plants.py`.
- Проверка, мои запуски 8 декабря, 16:54–17:03 (интерпретатор `C:\Projects\FusionMind\.venv`, `PYTHONPATH` = `src` этой рабочей копии):
  - новые тесты (3 файла): `94 passed in 1.65s`;
  - весь набор тестов ветки: `425 passed in 345.17s (0:05:45)`, журнал `v3\_tools\build\lead\checks\suite-exploratory.log`;
  - `python -m ruff check .`: `All checks passed!`;
  - `python -m ruff format --check .`: `46 files already formatted`;
  - `git status`: 9 новых файлов, изменённых и добавленных в индекс нет.

```powershell
cd C:\Projects\FusionMind-wt\feature\exploratory-tuners
```

```powershell
git add src/fusionmind_exploratory/README.md src/fusionmind_exploratory/__init__.py src/fusionmind_exploratory/__main__.py src/fusionmind_exploratory/bayes.py src/fusionmind_exploratory/illustrate.py src/fusionmind_exploratory/plants.py tests/test_exploratory_bayes.py tests/test_exploratory_illustration.py tests/test_exploratory_plants.py
```

```powershell
git commit -m "feat(exploratory): add exploratory search and harder models as a sibling package" -m "New package src/fusionmind_exploratory, outside the frozen src/fusionmind tree. No existing file is changed. bayes.py: exploratory Bayesian optimization of the PID gains (Gaussian-process model, expected improvement), numpy only, same tune() contract and CandidateBudget as the core tuners. plants.py: a second-order model and a model with a smooth input limit, run by the core runner through its plant argument. illustrate.py and __main__.py: an illustration run on the dev split only. Every output is labelled: exploratory, dev split, not evidence." -m "Not part of the planned comparison of search methods. No tune or test split is used. Verification: full suite 425 passed (331 existing, 94 new); ruff check and ruff format --check clean." -m "Co-authored-by: Claude <noreply@anthropic.com>"
```

```powershell
git push -u origin feature/exploratory-tuners
```

**Pull request.** Заголовок: `feat(exploratory): exploratory search and harder models (sibling package, dev split only)`

Текст:

1. Adds `src/fusionmind_exploratory/` and three new test files. No existing file is changed; nothing under `src/fusionmind/`, `configs/`, `protocol/`, `results/` or in `pyproject.toml` is touched.
2. `bayes.py`: an exploratory Bayesian-optimization tuner (Gaussian-process model, expected improvement, numpy only) with the same `tune(objective, bounds, budget_candidates, seed) -> TuningResult` contract as the core tuners; every candidate goes through `CandidateBudget`.
3. `plants.py`: a second-order model and a model with a smooth input limit, run by the core runner unchanged.
4. `python -m fusionmind_exploratory`: a short run on the dev split only. Every file carries the label `exploratory · dev split · not evidence`. It is not part of the planned comparison and says nothing about which search method is better.
5. Verification: full suite 425 passed (331 existing + 94 new); `ruff check .` and `ruff format --check .` clean. Not run on macOS locally.
6. Protected period (AGENTS.md rule 13): the run is an offline dev-split illustrative run. Adding new code is not on the Allowed list; no Not-allowed item is touched. Whether the harder models count as Tier 2 work, and whether to merge before the freeze, are human decisions.
7. Illustrative choices a person should confirm before any figure is shown: gain bounds Kp 0.1–2.5, Ki 0–0.6, Kd 0–1.5, `beta` 0.3, soft-limit scale 8.0, the practice batch of all 8 dev cases, the search settings.
8. Implemented by: Claude (AI agent), on the owner's brief WIS-13 of 2026-12-08. Independent review by: pending. Human decisions: unchanged, pending human sign-off.

## 2. `feature/open-benchmark`

- От: `origin/main`, коммит `6de9fde`. От ветки с пробным поиском не зависит.
- Файлы (10 новых, изменённых нет): `src/fusionmind_openbench/` (`README.md`, `__init__.py`, `__main__.py`, `api.py`, `cases.py`, `registry.py`, `runner.py`, `examples/__init__.py`, `examples/random_search.py`), `tests/test_open_benchmark.py`.
- Проверка, мои запуски 8 декабря, 17:00–17:06 (интерпретатор `C:\Projects\FusionMind\.venv`, `PYTHONPATH` = `src` этой рабочей копии):
  - новые тесты (1 файл): `85 passed in 1.34s`;
  - весь набор тестов ветки: `416 passed in 345.26s (0:05:45)`, журнал `v3\_tools\build\lead\checks\suite-openbench.log`;
  - `python -m ruff check .`: `All checks passed!`;
  - `python -m ruff format --check .`: `47 files already formatted`;
  - `git status`: 10 новых файлов, изменённых и добавленных в индекс нет;
  - один настоящий запуск на учебных случаях: первой строкой печатается метка `exploratory · dev split · not evidence`, порядка «кто лучше» в отчёте нет;
  - 17:19: в README заголовок «What the bench guarantees» заменён на «What the bench enforces» (без сильного слова); новые тесты после этого: `85 passed in 1.24s`.

```powershell
cd C:\Projects\FusionMind-wt\feature\open-benchmark
```

```powershell
git add src/fusionmind_openbench/README.md src/fusionmind_openbench/__init__.py src/fusionmind_openbench/__main__.py src/fusionmind_openbench/api.py src/fusionmind_openbench/cases.py src/fusionmind_openbench/examples/__init__.py src/fusionmind_openbench/examples/random_search.py src/fusionmind_openbench/registry.py src/fusionmind_openbench/runner.py tests/test_open_benchmark.py
```

```powershell
git commit -m "feat(openbench): add a plug-in bench for outside tuners on practice cases" -m "Add the sibling package src/fusionmind_openbench: the existing tuner contract as a runtime-checkable protocol, a name registry that refuses the names of the planned comparison, one shared objective over the practice cases, a runner with labelled text, CSV and JSON diagnostics, an example random search, a command line and a README. Add tests/test_open_benchmark.py (85 tests)." -m "No existing file changes and nothing is added under src/fusionmind. Exploratory, dev split only, not evidence. Tuners are not ranked. Verification: full suite 416 passed (331 existing, 85 new); ruff check and ruff format --check clean." -m "Co-authored-by: Claude <noreply@anthropic.com>"
```

```powershell
git push -u origin feature/open-benchmark
```

**Pull request.** Заголовок: `feat(openbench): plug-in bench for outside tuners on practice cases`

Текст:

1. Adds a new sibling package `src/fusionmind_openbench/` and `tests/test_open_benchmark.py`. No existing file is changed.
2. An outsider can register a tuner that follows the existing tuner contract and run it with `python -m fusionmind_openbench` under one set of rules: the same practice cases in the same order, the same bounds, budget, seed and score.
3. Every output starts with `exploratory · dev split · not evidence`. One row per tuner in the order given, no ranking. The package cannot name another split and refuses the names reserved for the planned comparison.
4. Frozen code: nothing is added under `src/fusionmind`; `pyproject.toml` and `requirements-lock.txt` are untouched.
5. Verification: full suite 416 passed (331 existing + 85 new); `ruff check .` and `ruff format --check .` clean. CI not yet run.
6. Limits: not a sandbox (a plug-in is ordinary Python in the same process, and `--plugin` executes the given file); the runner does not run a tuner twice to check that the same seed gives the same answer; the search box is illustrative (Kp 0.25–0.75, Ki 0–0.25, Kd 0–0.5).
7. Protected period (AGENTS.md rule 13): adding code is not on the Allowed list. Nothing on the Not-allowed list is done. Whether to merge now or after the period is a human decision.
8. Implemented by: Claude (AI agent), on the owner's brief WIS-13 of 2026-12-08. Independent review by: pending. Human decisions: unchanged, pending human sign-off.

## 3. `feature/jury-mode`

- От: `feature/m6-dashboard`, коммит `eb1f04e`, **не от `main`**. Эта база отстаёт от `origin/main` на 7 коммитов, и в ней 10 коммитов дашборда, которых в `main` ещё нет.
- Файлы (36, все в `dashboard/`, вне этой папки ничего не менялось): 33 изменённых и 3 новых (`dashboard/backend/mode.py`, `dashboard/tests/test_jury_mode.py`, `dashboard/tests/test_result_slot.py`). Изменённые: `git diff --shortstat` → `33 files changed, 2443 insertions(+), 745 deletions(-)`.
- Что внутри. Режим для жюри включён по умолчанию; режим разработчика (два регулятора на стенде, таблица) включается переменной `FM_DASHBOARD_MODE=developer` до запуска. На стенде один регулятор и одна фраза о каждом запуске, без сравнения. Новый экран «Try to cheat»: член жюри меняет одно сохранённое число в копии, проверка файлов его отклоняет. Экран результата выключен, пока нет одного прогона финального теста, прошедшего все восемь проверок. Слово «thrust» заменено на «output», метки MOCK убраны. Подробно: `v3\reports\jury.md`.
- Существующие тесты (правило 5): ни один не пропущен, не удалён и не ослаблен. Ожидания изменены там, где режим жюри меняет поведение (`test_app_smoke.py`, `test_bench.py`, `test_verdict.py`, `conftest.py`); старые проверки двух регуляторов и семи кнопок сохранены как тесты режима разработчика. Один тест заменён новым под новый порядок нажатий: `test_tamper_one_action_breaks_the_seal_and_resets` → `test_cheat_two_clicks_break_the_seal_and_one_puts_it_back`; он проверяет то же самое (отказ, понятная причина, сохранённые файлы не тронуты, возврат). В `test_tamper.py` только добавлены тесты и расширен один импорт. Каждая правка: `v3\reports\jury.md`, раздел 5. Эту замену стоит посмотреть при ревью.
- Проверка, мои запуски 8 декабря, 18:38 (интерпретатор `C:\Projects\FusionMind\.venv`, `PYTHONPATH` = эта рабочая копия и её `src`):
  - тесты дашборда: `271 passed in 9.22s`;
  - `python -m ruff check --no-cache .`: `All checks passed!`;
  - `python -m ruff format --check --no-cache .`: `81 files already formatted`;
  - `git status`: 36 файлов, в индексе ничего; HEAD `eb1f04e`.
- Проверка помощника, журналы прочитаны мной:
  - весь набор тестов ветки: `296 passed in 306.35s (0:05:06)`, журнал `v3\_tools\build\jury2\suite.log`;
  - тот же `dashboard/` поверх копии `origin/main` (`6de9fde`, выгружена через `git archive`, только чтение): тесты дашборда `271 passed in 14.33s`, ruff чист, журнал `v3\_tools\build\jury2\compat.log`;
  - проверка экранов `dashboard/design/final/check_app.py`: в полном прогоне до исправлений прошли 23 проверки из 25, и сама проверка остановилась на устаревшем имени элемента; все три находки исправлены; повторный прогон на затронутых экранах: `26 of 26 checks passed`.

**До слияния важно:**

1. **Ветка отстаёт от `main` на 7 коммитов.** Её ядро пишет и ждёт правила проверки `fusionmind-verification-v1`, а `main` пишет `fusionmind-verification-v2`. Настоящий прогон финального теста, сделанный кодом из `main`, здесь будет отклонён, и экран результата останется выключенным, пока ветку не перенесут на `main` (rebase) или не сольют. Экран при этом не покажет ничего непроверенного: он просто не включится. Сам дашборд на ядре из `main` работает (проверка выше).
2. **`MARGIN = 0.5` и `FAILURE_CAP = 0.05`** (в `dashboard/backend/results.py`) взяты из неподписанного предложения правил от 2 декабря. Их нужно сверить с подписанными правилами до показа результата (пункт 24 в `dashboard/design/GAPS_FOR_SANZHAR.md`).
3. **Картинка Марса** рисует один небольшой аппарат, а правило проекта о рисунках аппаратов (R-09) их не допускает. Она оставлена как иллюстрация с постоянной подписью; это вопрос к тебе и Санжару (пункт 22 там же).
4. **На выступлении открывай браузер во весь экран (F11).** В окне ниже 700 пикселей экраны прокручиваются; от 1366×768 и выше каждый экран помещается целиком (D-063).

```powershell
cd C:\Projects\FusionMind-wt\feature\jury-mode
```

```powershell
git add dashboard/EXPLAIN-RU.md dashboard/README.md dashboard/app.py dashboard/backend/bench.py dashboard/backend/claims.py dashboard/backend/episodes.py dashboard/backend/mode.py dashboard/backend/results.py dashboard/backend/tamper.py dashboard/backend/verdict.py dashboard/design/DECISIONS.md dashboard/design/GAPS_FOR_SANZHAR.md dashboard/design/final/check_app.py dashboard/tests/conftest.py dashboard/tests/test_app_smoke.py dashboard/tests/test_bench.py dashboard/tests/test_jury_mode.py dashboard/tests/test_result_slot.py dashboard/tests/test_tamper.py dashboard/tests/test_verdict.py dashboard/ui/art.py dashboard/ui/assets/bench.css dashboard/ui/assets/bench.html dashboard/ui/assets/bench.js dashboard/ui/assets/kit.css dashboard/ui/assets/screens.css dashboard/ui/assets/sim.js dashboard/ui/assets/streamlit.css dashboard/ui/kit.py dashboard/ui/page.py dashboard/ui/theme.py dashboard/views/break_it.py dashboard/views/overview.py dashboard/views/registry.py dashboard/views/results.py dashboard/views/tamper_check.py
```

```powershell
git commit -m "feat(dashboard): jury mode (one controller, try to cheat, result slot off until a verified run)" -m "Jury view is the default; the developer view needs FM_DASHBOARD_MODE=developer. Bench: one controller, one sentence per run, no comparison. Try to cheat: change one saved number in a sealed copy, the file check rejects it. The result screen appears only when one final-test run passes every check and holds the primary comparison. The word thrust is now output; MOCK tags and pending markers removed." -m "Docs: README, EXPLAIN-RU, DECISIONS D-057..D-065, GAPS items 22-24. Verification: dashboard tests 271 passed; ruff check and ruff format --check clean; core suite 296 passed; the dashboard tests and ruff also pass on main's core." -m "Co-authored-by: Claude <noreply@anthropic.com>"
```

```powershell
git push -u origin feature/jury-mode
```

**Pull request.** База: `feature/m6-dashboard` (она есть на сервере). Когда дашборд попадёт в `main`, базу можно сменить на `main`. Заголовок: `feat(dashboard): jury mode (one controller, try to cheat, result slot off until a verified run)`

Текст:

1. Jury mode for the dashboard (WIS-13). The default view is safe to show a jury: one controller on the bench, no comparison of the two searches before a verified final result exists, plain wording, the mandatory labels on practice data. The developer view keeps the round-4 screens behind `FM_DASHBOARD_MODE=developer`.
2. New screen "Try to cheat": a visitor changes one saved number in a sealed practice copy and the project's own file check rejects it. The saved run is only read; the copy is deleted. The limit of the check is printed under the screen.
3. The result screen switches on only when one final-test run passes the existing eight checks and holds the main comparison. It shows tracking error only, with `MARGIN` and `FAILURE_CAP` from the unsigned proposal of 2 December 2026, to be checked against the signed rules.
4. Base: `feature/m6-dashboard` at `eb1f04e`, 7 commits behind `main`. Its core uses verification policy v1; main writes v2. A real final-test run made by main's code keeps the result screen off here until this branch is rebased on main or merged. The dashboard tests and ruff pass on main's core (scratch export of `6de9fde`).
5. Existing tests: none skipped, deleted or weakened. Expectations changed where the jury view changes behaviour; the old two-controller and seven-key checks are kept as developer-view tests. `test_tamper_one_action_breaks_the_seal_and_resets` is replaced by `test_cheat_two_clicks_break_the_seal_and_one_puts_it_back`, which checks the same things (rejection, plain reason, saved files unchanged, reset). Please review this replacement.
6. Checks: dashboard tests 271 passed; `ruff check` and `ruff format --check` clean; core suite 296 passed; `check_app.py` 26 of 26 on the screens touched after its findings were fixed (the full run before the fixes: 23 of 25, and the checker stopped on an outdated selector; all three fixed).
7. Protected-period rule touched: none. The dashboard reads `results/tier1-v1/dev` (the bench; Try to cheat changes only a temporary copy) and looks for a final-test run only through the existing loader, now on every page run. It adds no call to evaluate, tune or replay anything.
8. Known limits: the Mars picture draws one small craft, against the rule on vehicle imagery; it is kept as an illustration with its caption (GAPS item 22). Windows under 700 px tall scroll (D-063).
9. Implemented by: Claude (AI agent), on the owner's brief WIS-13 of 2026-12-08. Independent review by: pending. Human decisions: unchanged, pending human sign-off.

## После коммитов

Рабочие копии можно убрать, когда ветки отправлены на сервер. Это по желанию:

```powershell
git -C C:\Projects\FusionMind worktree list
```
