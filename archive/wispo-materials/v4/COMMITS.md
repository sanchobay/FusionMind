# Что закоммитить и как (WIS-13 и WIS-14)

Три ветки и три рабочие копии созданы в WIS-13. В WIS-14 (пункт 5, режим для жюри) менялась только папка `dashboard/` в рабочей копии `feature/jury-mode`. В git ничего не записано: ни `git add`, ни commit, ни push, ни pull request. Это делаешь ты, командами ниже. Папка `C:\Projects\FusionMind` осталась на ветке `feature/m6-dashboard` (`eb1f04e`), как была.

Разделы 1 и 2 перенесены из `v3\COMMITS.md` без изменений (слова «мои запуски» там означают запуски ведущего агента в WIS-13). Раздел 3 переписан по текущему `git status` рабочей копии.

Каждая команда стоит в своём блоке. Выполняй их по порядку внутри одной ветки.

| Ветка | От чего | Что в ней | Состояние |
|---|---|---|---|
| `feature/exploratory-tuners` | `origin/main` (`6de9fde`) | пробный третий поиск и две модели сложнее | не для WISPO; готова, проверена в WIS-13 |
| `feature/open-benchmark` | `origin/main` (`6de9fde`) | открытый стенд: «подключи свой метод» | не для WISPO; готова, проверена в WIS-13 |
| `feature/jury-mode` | `feature/m6-dashboard` (`eb1f04e`), не `main` | режим для жюри в дашборде, экран «Try to cheat», правки по приёмке M6-I | готова; тесты дашборда, ruff и проверка экранов прошли 9 декабря (числа в разделе 3) |

## Что нужно знать до коммитов

1. **Почему новый код лежит рядом, а не в `src/fusionmind/`.** В `src/fusionmind/protocol.py:25` записано, какой код «заморожен» после подписания правил: `("src/fusionmind", "pyproject.toml", "requirements-lock.txt")`. Любой новый файл внутри `src/fusionmind/` после этого остановил бы защищённые запуски Санжара. Поэтому оба новых пакета лежат рядом: `src/fusionmind_exploratory/` и `src/fusionmind_openbench/`. `pyproject.toml` менять не пришлось: он сам находит все пакеты в `src` (`[tool.setuptools.packages.find] where = ["src"]`). Новых зависимостей нет, `requirements-lock.txt` не тронут.
2. **Две новые ветки независимы.** Обе отходят от `origin/main` и не импортируют друг друга. Сливать можно в любом порядке. Когда обе будут в `main`, пробный поиск подключается к стенду одной строкой: `register(BayesSearch)`. Вместе их пока никто не запускал.
3. **Ветка для жюри отходит от `feature/m6-dashboard`**, а та отстаёт от `main` на 7 коммитов. Pull request для неё открывай в `feature/m6-dashboard` или в `main` после того, как туда попадёт сам дашборд. Что из этого следует для экрана результата, написано в разделе 3.
4. **Сейчас «защищённый период» (7–9 декабря, правило 13 в `AGENTS.md`).** Работа сделана по твоим заданиям; одобрение Санжара записано с твоих слов. Добавление нового кода в список разрешённого на эти дни не входит, из запрещённого ничего не сделано: нет запусков настройки и теста, не тронуты `results/`, `protocol/`, замороженные конфигурации и ядро. Правки WIS-14 тоже только в `dashboard/`; папки `results/tier1-v1/test` и `results/tier1-v1/tune` не открывались. Когда сливать ветки, до финального теста или после, решают люди. Совет WIS-13: после теста, чтобы ничего не менялось вокруг него.
5. **Существующие тесты не пропускались и не ослаблялись** (правило 5). Где режим жюри меняет поведение, изменены ожидания; список в разделе 3.
6. **Источник для байесовского поиска в коде не указан**: в README и в JSON стоит `[reference to be added by the paper author]`. По правилу 7 источник вносит человек через `docs/citations.toml`. Проверенные записи есть в `v3\paper\references-verified.md`.
7. **При `git add` git может написать `LF will be replaced by CRLF the next time Git touches it`.** Это не ошибка: у тебя включён `core.autocrlf`, в репозиторий файлы попадут с LF, как и остальные.

## 1. `feature/exploratory-tuners`

**не для WISPO: код в защищённый период не добавляется; коммит по решению команды**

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

**не для WISPO: код в защищённый период не добавляется; коммит по решению команды**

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

- От: `feature/m6-dashboard`, коммит `eb1f04e`, **не от `main`** (`origin/feature/m6-dashboard` указывает на тот же `eb1f04e`). Эта база отстаёт от `origin/main` (`6de9fde`) на 7 коммитов, и в ней 10 коммитов дашборда, которых в `main` ещё нет.
- Файлы (37, все в `dashboard/`, вне этой папки ничего не менялось): 34 изменённых и 3 новых (`dashboard/backend/mode.py`, `dashboard/tests/test_jury_mode.py`, `dashboard/tests/test_result_slot.py`). Изменённые: `git diff --shortstat` → `34 files changed, 3032 insertions(+), 855 deletions(-)` (вместе с тремя новыми файлами 37). По сравнению с WIS-13 добавился один файл: `dashboard/tests/test_guards.py` (изменён только комментарий).
- Что внутри (WIS-13). Режим для жюри включён по умолчанию; режим разработчика (два регулятора на стенде, таблица) включается переменной `FM_DASHBOARD_MODE=developer` до запуска. На стенде один регулятор и одна фраза о каждом запуске, без сравнения. Экран «Try to cheat»: член жюри меняет одно сохранённое число в копии, проверка файлов его отклоняет (9 декабря заменено путём чек-листа, см. ниже). Слово «thrust» заменено на «output», метки MOCK убраны. Подробно: `v3\reports\jury.md`.
- Что добавилось в WIS-14 (приёмка M6-I, подробно `v4\reports\dashboard.md`):
  - в режиме жюри экрана результата нет вообще, даже если появится проверенный финальный прогон; адрес `?screen=results` открывает Overview; строка статуса всегда кончается «experiments pending». Экран результата остался только в режиме разработчика (D-066);
  - картинка Марса только в режиме разработчика; в режиме жюри единственная картинка — схема контура (D-067);
  - Overview начинается с главной строки команды, дословно, и под схемой (от 1340 пикселей ширины — рядом со схемой) стоит маленькая панель «Assumptions and claims»: допущения, что утверждаем и чего нет, повторы только на одном компьютере, защита новых случаев держится на порядке работы (D-068);
  - ось на стенде подписана «output, dimensionless»; кнопка после прогона называется «play again», а не «replay» (D-069);
  - 9 декабря, по чек-листу Санжара (`sanzhar-2026-12-08b`, `Live-demo-review-checklist.md`): экран «Try to cheat» переделан (D-070). Одна оранжевая кнопка ведёт по пяти шагам чек-листа: свежая копия совпадает; во второй копии в конец `episodes.csv` добавлен один перевод строки, отпечаток не совпадает, файл назван; нечитаемый и удалённый файл дают ошибку «Verification could not finish…», а не совпадение; копия, восстановленная из оригинала, снова совпадает, временная папка удаляется. Эталон — `manifest.json` пробного прогона, лежит отдельно и не меняется, его отпечаток на экране на каждом шаге; каждый шаг пишется строкой «[try to cheat] …» в терминал. На экране фраза «Say:» из чек-листа дословно и его границы проверки. Слова — по `Proposed-offline-wording.md`. Метка на данных пробного прогона теперь «development practice run · illustrative · not evidence» (было «DEV · illustrative · not evidence»). Шаг WIS-13 «измени одно сохранённое число» убран: путь чек-листа его заменяет.
- Тесты (правило 5): ни один не пропущен и не ослаблен. WIS-13: ожидания изменены там, где режим жюри меняет поведение (`test_app_smoke.py`, `test_bench.py`, `test_verdict.py`, `conftest.py`); старые проверки двух регуляторов и семи кнопок сохранены как тесты режима разработчика; `test_tamper_one_action_breaks_the_seal_and_resets` заменён на `test_cheat_two_clicks_break_the_seal_and_one_puts_it_back`, который проверяет то же самое (подробно `v3\reports\jury.md`, раздел 5). WIS-14: в `test_app_smoke.py` тест `test_results_evidence_from_a_verified_run` теперь идёт в режиме разработчика (экран результата есть только там), его проверки те же; ожидания стенда жюри расширены (нет Марса, ось безразмерная); в новых файлах WIS-13 (`test_jury_mode.py`, `test_result_slot.py`) две проверки «с проверенным прогоном экран результата и статус включаются» заменены проверками «посетитель их не видит никогда», а прежние проверки перенесены в режим разработчика; в `test_guards.py` изменён только комментарий. 9 декабря (D-070): тесты шага «измени число» из WIS-13 (`test_tamper.py`, `test_app_smoke.py`, в том числе `test_cheat_two_clicks_break_the_seal_and_one_puts_it_back`) заменены тестами пяти шагов чек-листа: порядок и ответы, копии и эталон раздельно, удаление временной папки, ошибка вместо ответа при пропавшей папке, совпадение с проверкой ядра `verify_payloads`, отказ при негодном эталоне, скорость, отсутствие слов результата и границы проверки на экране; ожидание метки в `test_jury_mode.py` — новая метка. Эти замены стоит посмотреть при ревью.
- Проверка, мои запуски 9 декабря после всех правок (интерпретатор `C:\Projects\FusionMind\.venv`, `PYTHONPATH` = эта рабочая копия и её `src`, всё под общей блокировкой `v4\_tools\lock.ps1`):
  - тесты дашборда `python -m pytest dashboard/tests -p no:cacheprovider -q`: `268 passed in 11.31s` (8 декабря было 284: тесты шага «измени число» заменены меньшим числом тестов пяти шагов);
  - `python -m ruff check --no-cache dashboard`: `All checks passed!`;
  - `python -m ruff format --check --no-cache dashboard`: `44 files already formatted`;
  - проверка экранов в браузере `dashboard/design/final/check_app.py` (все размеры от 390 до 1920, светлая и тёмная тема, клавиатура, уменьшенное движение): `34 of 34 checks passed`, в том числе пять шагов «Try to cheat» в 72 состояниях; отчёт `v4\_tools\build\dashboard\check-app-run3.json`;
  - `git status`: 37 файлов, в индексе ничего; HEAD `eb1f04e`.
- Не повторялось после WIS-14 (правки только в `dashboard/`): весь набор тестов ветки (в WIS-13: `296 passed in 306.35s`, журнал `v3\_tools\build\jury2\suite.log`) и проверка дашборда поверх ядра `main` (в WIS-13: `271 passed`, журнал `v3\_tools\build\jury2\compat.log`).

**До слияния важно:**

1. **Ветка отстаёт от `main` на 7 коммитов.** Её ядро пишет и ждёт правила проверки `fusionmind-verification-v1`, а `main` пишет `fusionmind-verification-v2`. Настоящий прогон финального теста, сделанный кодом из `main`, здесь будет отклонён, и экран результата в режиме разработчика останется выключенным, пока ветку не перенесут на `main` (rebase) или не сольют. Экран при этом не покажет ничего непроверенного: он просто не включится.
2. **`MARGIN = 0.5` и `FAILURE_CAP = 0.05`** (в `dashboard/backend/results.py`) взяты из неподписанного предложения правил от 2 декабря. Их нужно сверить с подписанными правилами до показа результата (пункт 24 в `dashboard/design/GAPS_FOR_SANZHAR.md`).
3. **Картинки Марса в режиме жюри больше нет** (D-067). В режиме разработчика она осталась с постоянной подписью; вопрос о правиле против рисунков аппаратов (R-09) теперь касается только режима разработчика (пункт 22 там же).
4. **После финального теста режим жюри не изменится сам.** Если появится проверенный прогон, Overview напишет «Final comparison run, once, on unseen cases» и «Its result is not shown in this view.», а строка статуса останется «experiments pending». Что показывать жюри после теста, решаете вы с Санжаром.
5. **На выступлении открывай браузер во весь экран (F11).** В окне ниже 700 пикселей экраны прокручиваются; от 1366×768 и выше каждый экран помещается целиком (D-063).

```powershell
cd C:\Projects\FusionMind-wt\feature\jury-mode
```

```powershell
git add dashboard/EXPLAIN-RU.md dashboard/README.md dashboard/app.py dashboard/backend/bench.py dashboard/backend/claims.py dashboard/backend/episodes.py dashboard/backend/mode.py dashboard/backend/results.py dashboard/backend/tamper.py dashboard/backend/verdict.py dashboard/design/DECISIONS.md dashboard/design/GAPS_FOR_SANZHAR.md dashboard/design/final/check_app.py dashboard/tests/conftest.py dashboard/tests/test_app_smoke.py dashboard/tests/test_bench.py dashboard/tests/test_guards.py dashboard/tests/test_jury_mode.py dashboard/tests/test_result_slot.py dashboard/tests/test_tamper.py dashboard/tests/test_verdict.py dashboard/ui/art.py dashboard/ui/assets/bench.css dashboard/ui/assets/bench.html dashboard/ui/assets/bench.js dashboard/ui/assets/kit.css dashboard/ui/assets/screens.css dashboard/ui/assets/sim.js dashboard/ui/assets/streamlit.css dashboard/ui/kit.py dashboard/ui/page.py dashboard/ui/theme.py dashboard/views/break_it.py dashboard/views/overview.py dashboard/views/registry.py dashboard/views/results.py dashboard/views/tamper_check.py
```

```powershell
git commit -m "feat(dashboard): jury mode (one controller, try to cheat, no result screen for visitors)" -m "Jury view is the default; the developer view needs FM_DASHBOARD_MODE=developer. Bench: one controller, one sentence per run, no comparison. The word thrust is now output; MOCK tags removed." -m "Delivery review (M6-I): the jury view has no result screen at all (the results address opens the Overview), and its status line always ends with experiments pending. The Mars example is in the developer view only. The Overview opens with the team's main line and a small Assumptions and claims panel. The bench axis reads output, dimensionless, and the key after a run reads play again. The developer view keeps the result screen, which appears only when one final-test run passes every check." -m "Try to cheat follows the science owner's live-demo checklist: one key, five steps in a temporary folder (unchanged copy matches; one newline appended to episodes.csv is a mismatch naming the file; unreadable and missing files stop the check with an error; the copy restored from the original matches again). The practice run's manifest is the reference, kept apart and unchanged, its fingerprint on screen; each step is printed to the terminal. The checklist's sentence and scope are on the screen word for word. Practice label: development practice run, illustrative, not evidence." -m "Docs: README, EXPLAIN-RU, DECISIONS D-057..D-070, GAPS items 7, 20 and 22-24. Verification: dashboard tests 268 passed; ruff check and ruff format --check clean on dashboard; app check 34 of 34." -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

```powershell
git push -u origin feature/jury-mode
```

**Pull request.** База: `feature/m6-dashboard` (она есть на сервере). Когда дашборд попадёт в `main`, базу можно сменить на `main`. Заголовок: `feat(dashboard): jury mode (one controller, try to cheat, no result screen for visitors)`

Текст:

1. Jury mode for the dashboard (WIS-13), revised after the M6-I delivery review (WIS-14, item 5). The default view is safe to show a jury: one controller on the bench, no comparison of the two searches, no result screen, plain wording, the labels on practice data. The developer view keeps the round-4 screens and the result screen behind `FM_DASHBOARD_MODE=developer`.
2. New screen "Try to cheat", following the science owner's live-demo checklist (D-070): one key runs five steps in a temporary folder. A fresh copy matches the reference; a second copy with one newline appended to `episodes.csv` is a mismatch and the episode file is named; an unreadable and then a missing episode file stop the check with an error, never a match; the copy restored from the original matches again and the folder is deleted. The reference is the practice run's `manifest.json`, kept apart and unchanged, its fingerprint on screen; each step prints one "[try to cheat]" line for the rehearsal record. The checklist's "Say:" sentence and its scope are on the screen word for word. The saved run is only read.
3. Delivery review: the jury view never has a result screen (`?screen=results` opens the Overview) and its status line always ends with "experiments pending"; the Mars example is in the developer view only; the Overview opens with the team's main line and a small "Assumptions and claims" panel (one dimensionless quantity, no plasma, reactor or engine; what is and is not claimed; exact repeats checked on one computer only; the unseen-case safeguards rest on procedure); the bench axis reads "output, dimensionless"; the key after a run reads "play again"; the practice label reads "development practice run · illustrative · not evidence". Decisions D-066 to D-070.
4. The result screen (developer view only) switches on only when one final-test run passes the existing eight checks and holds the main comparison. It shows tracking error only, with `MARGIN` and `FAILURE_CAP` from the unsigned proposal of 2 December 2026, to be checked against the signed rules.
5. Base: `feature/m6-dashboard` at `eb1f04e`, 7 commits behind `main`. Its core uses verification policy v1; main writes v2. A real final-test run made by main's code keeps the result screen off here until this branch is rebased on main or merged.
6. Existing tests: none skipped, deleted or weakened. Expectations changed where the jury view changes behaviour; the old two-controller and seven-key checks are kept as developer-view tests, and `test_results_evidence_from_a_verified_run` now runs in the developer view, where the result screen lives. `test_tamper_one_action_breaks_the_seal_and_resets` and the other tests of the number-editing step are replaced by tests of the checklist's five steps (order and answers, copies and reference apart, the temporary folder deleted, an error when the folder is gone, agreement with the core's `verify_payloads`, refusal of an unusable reference, speed, no result words on the screen). Please review these changes.
7. Checks on 9 December 2026, after all changes: dashboard tests 268 passed in 11.31 s; `ruff check` and `ruff format --check` clean on `dashboard/` (44 files); browser check of every screen at 390 to 1920 px, light and dark, keyboard and reduced motion: 34 of 34 passed, the five Try to cheat steps in 72 states. Not repeated after the delivery-review changes, which touch only `dashboard/`: the core suite (296 passed on the WIS-13 state) and the dashboard tests on main's core (271 passed on the WIS-13 state).
8. Protected-period rule touched: none. The dashboard reads `results/tier1-v1/dev` (the bench; Try to cheat changes only a temporary copy) and looks for a final-test run only through the existing loader. It adds no call to evaluate, tune or replay anything. Usage statistics are off (`gatherUsageStats = false`) and the app fetches nothing from the network.
9. Known limits: windows under 700 px tall scroll (D-063). After a verified final run the jury view still shows "experiments pending" and no result, while the Overview says the comparison was run; what the jury sees after the final test is a team decision.
10. Implemented by: Claude (AI agent), on the owner's briefs WIS-13 and WIS-14 of 2026-12-08 and the lead's revision of 2026-12-08, 23:55. Independent review by: pending. Human decisions: unchanged, pending human sign-off.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

## После коммитов

Рабочие копии можно убрать, когда ветки отправлены на сервер. Это по желанию:

```powershell
git -C C:\Projects\FusionMind worktree list
```
