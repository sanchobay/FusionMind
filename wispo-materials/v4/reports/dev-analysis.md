# WIS-19: анализ на dev-split — отчёт

**dev split · preliminary · not the preregistered test.** Все числа ниже — из dev-прогона 9 декабря 00:30–00:32 (логи в `docs/dev-analysis/` рабочей копии) или из файлов с указанной строкой. Это не результат и не доказательство (ADR-007, пункт 10, `docs/ADR-007.md:33`).

## Что сделано

- Рабочая копия `C:\Projects\FusionMind-wt\feature\dev-analysis`, ветка `feature/dev-analysis` от `origin/main` (`6de9fde`). `C:\Projects\FusionMind` не тронута (осталась на `feature/m6-dashboard`).
- **a) Правило с четырьмя исходами.** В `main` его нет: `docs/ADR-007.md:37` — «Part B … none fixed yet». Правило взято из предложения в пакете Санжара: `sanzhar-2026-12-08b\small\Publication-v3\preview\docs\ADR-007.md`, строки 56, 63, 68, 74–83 (там же сказано, что это «refined December 2 design»), и `…\December-07-G2-record\G2-review\Human-approval-record.md`, строки 13, 27, 33–40. Отсюда MARGIN = 0.5 IAE, FAILURE_CAP = 5%, n = 400 случаев, «Exactly 20 passes». Функция `decide()` в `src/fusionmind_devanalysis/decision.py` даёт: cross-entropy better / grid better / no practical difference / unclear, плюс номер правила и причину.
- **b) и c)** Скрипт `scripts/dev_analysis/run_dev_analysis.py` запускает существующий код (сетка, CEM, `PIDObjective`) только на dev: 5 обучающих батчей по 32 dev-случая, 20 сидов CEM, 400 отдельных dev-случаев для оценки, настройки как в предложении (M = 1000, сетка 10×10×10, CEM 50/5, σ 0.25/0.02, границы Kp 0.05–2.5, Ki 0–0.6, Kd 0–2.0). Всего 29 поисков, 2 мин 38 с.
- Ядро `src/fusionmind/`, конфиги, `pyproject.toml`, `requirements-lock.txt`, `results/`, `protocol/` не менялись. Папки tune/test не открывались, защищённых запусков не было. git: только `worktree add` по заданию; add/commit/push не было.

## Главные числа (dev split · preliminary · not the preregistered test)

| Что | Число | Откуда |
|---|---|---|
| Типичный IAE на dev (11 600 эпизодов) | медиана 5.021, IQR 2.346 (Q1 4.423, Q3 6.768) | `summary.json` → `pooled_eval_iae_all_runs` |
| 0.5 IAE относительно типичного | 9.96% медианы, 0.21 IQR | там же |
| Сбои на dev | 0 из 11 600 эпизодов оценки, 0 из 29 000 кандидатов, 0 из 928 000 эпизодов настройки | `summary.json` → `pooled_*` |
| CEM против сетки, 20 сидов | нижняя медиана Δ от −0.0183 до −0.0079; все CI внутри [−0.0296; 0.0188]; 99.5–100% пар с \|Δ\| < 0.5; все 20 раз «no practical difference» | `comparisons.csv`, строки 1–20 |
| Разброс CEM по сидам | медиана IAE оценки 4.9747–4.9940; Kp 1.6673–1.6803; J 5.4011–5.4015; время 4.40–4.70 с | `runs.csv` |
| Сетка | детерминирована: сид не нужен, на одном батче всегда те же коэффициенты | тест `test_dev_tuning_is_reproducible_and_grid_is_deterministic` |
| Влияние обучающего батча | сетка, батч 4 против батча 0: Δ = +0.5835, CI [0.4644; 0.6874] → «unclear» | `comparisons.csv`, последняя строка |

Вывод для обоснования (на dev): 0.5 — около 10% типичного IAE; разница от сида CEM не больше 0.0117, то есть мала по сравнению с порогом; а выбор 32 обучающих случаев сдвигает результат примерно на сам порог. Обосновать порог 5% по dev нельзя: сбоев на dev нет.

## Файлы (все новые, в рабочей копии)

- `src/fusionmind_devanalysis/__init__.py`, `decision.py`, `devruns.py`, `analysis.py`
- `scripts/dev_analysis/run_dev_analysis.py`
- `tests/test_dev_analysis.py` (35 тестов)
- `docs/dev-analysis/DEV-ANALYSIS.md` (полный отчёт с таблицами и цитатами), `summary.json`, `runs.csv`, `comparisons.csv`, `eval_episodes.csv` (≈ 0.5 МБ)

## Проверка (мои запуски 9 декабря, интерпретатор `C:\Projects\FusionMind\.venv`, `PYTHONPATH` = `src` рабочей копии)

- `python -m pytest -q tests/test_dev_analysis.py`: `35 passed`;
- весь набор: `366 passed in 259.93s (0:04:19)` (331 прежних + 35 новых);
- `python -m ruff check .`: `All checks passed!`; `python -m ruff format --check .`: `44 files already formatted`;
- `diff -r .agents/skills .claude/skills`: пусто;
- `git status`: 11 новых файлов, изменённых нет.

Решения людей: без изменений — ждут подписи людей. Прошедшие тесты не являются одобрением.

## Команды для коммита (делает Ельжан)

Защищённый период (правило 13 в `AGENTS.md`): dev-прогоны в списке разрешённого, добавление кода — нет. Когда сливать, решают люди.

```powershell
cd C:\Projects\FusionMind-wt\feature\dev-analysis
```

```powershell
git add src/fusionmind_devanalysis/__init__.py src/fusionmind_devanalysis/analysis.py src/fusionmind_devanalysis/decision.py src/fusionmind_devanalysis/devruns.py scripts/dev_analysis/run_dev_analysis.py tests/test_dev_analysis.py docs/dev-analysis/DEV-ANALYSIS.md docs/dev-analysis/summary.json docs/dev-analysis/runs.csv docs/dev-analysis/comparisons.csv docs/dev-analysis/eval_episodes.csv
```

```powershell
git commit -m "feat(dev-analysis): four-outcome decision rule and dev-split margin and seed analysis" -m "New sibling package src/fusionmind_devanalysis (src/fusionmind unchanged). decide() implements the proposed ADR-007 Part B outcome rule (margin 0.5 IAE, inclusive 5% failure cap, 20 of 400) from the December 7-8 proposal; it is not yet in main. scripts/dev_analysis runs the existing grid and CEM tuners on the dev split only: 5 tuning batches, 20 CEM seeds, 400 disjoint dev evaluation cases. Logs and DEV-ANALYSIS.md in docs/dev-analysis, labelled dev split, preliminary, not the preregistered test." -m "No tune or test data used; no protected run. Verification: full suite 366 passed (331 existing, 35 new); ruff check and ruff format --check clean." -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

```powershell
git push -u origin feature/dev-analysis
```

Implemented by: Claude (AI agent) по заданию WIS-19. Independent review by: pending.

## Вопросы Санжару

1. Правила нет в `main` (`docs/ADR-007.md:37`). Реализовывать именно текст из preview (строки 74–83)?
2. Правило 5 («нет практической разницы») не смотрит на сбои: при c = 20, b = 0 и узком CI около нуля исход — «no practical difference». Так и задумано?
3. Для n ≠ 400 порог считается как floor(0.05 · n) включительно (например, 1 из 32). Согласен?
4. На dev сбоев ноль, поэтому 5% по dev не обосновать. Записать его как априорный выбор?
5. Обучающий батч из 32 случаев влияет на результат порядка самого порога (до +0.58), а сид CEM — почти не влияет. Упомянуть это в предрегистрации?
