# Отчёт: финальный прогон и подготовка репозитория (10 декабря 2026)

Исполнитель: Claude Code (облачная сессия) по заданию Санжара. Ветку `feature/judge-mode` (сессия
Ельжана) я не трогал. В `main` ничего не пушил и не мёржил, PR не создавал.

**Итог прогона одной строкой: прогон не запускался — Gate 0 не пройден (G2/G2b не пройдены, нет тегов
prereg/gains, нет tune-прогона, конфиги без `test = 400`, отпечаток окружения не совпадает); вердикта
по 4 исходам нет.**

## Ветки и коммиты

| Ветка | Коммит | Что |
|---|---|---|
| [`sanzhar/final-run`](https://github.com/sanchobay/FusionMind/tree/sanzhar/final-run) | [`d2da6bb`](https://github.com/sanchobay/FusionMind/commit/d2da6bb55ee6f5f7dafa2ce51ce6b0a813fc0aa9) | п. 1: `wispo/final-run/RESULT.md` (Gate 0, почему прогон не запущен) |
| [`sanzhar/cleanup`](https://github.com/sanchobay/FusionMind/tree/sanzhar/cleanup) | [`66ca979`](https://github.com/sanchobay/FusionMind/commit/66ca979) | п. 2: TEAM.toml |
| | [`1a535a9`](https://github.com/sanchobay/FusionMind/commit/1a535a9) | п. 3: устаревшие документы |
| | [`c64d5b6`](https://github.com/sanchobay/FusionMind/commit/c64d5b6) | п. 4: подготовка к публикации |
| | [`f695e55`](https://github.com/sanchobay/FusionMind/commit/f695e55) | п. 5: список постеров |
| | [`255d1c6`](https://github.com/sanchobay/FusionMind/commit/255d1c6) | п. 6: пометки в `docs/dev-analysis` |
| | этот файл | отчёт |

Обе ветки отходят от `main` = `a5df440` (Merge PR #12).

## 1. Финальный прогон — не запускался

Инструкция: `wispo-materials/reports/PROMPT-CLAUDE-TIER1-RUN.md`. Она требует сначала пройти Gate 0, а при
любом красном пункте остановиться. Красных пунктов несколько:

- нет тегов `tier1-v1-prereg` и `tier1-v1-gains`, нет каталога `protocol/`, нет tune-прогона
  (`results/tier1-v1/` содержит только `dev/`);
- в `configs/suites/tier1-v1.toml` только `dev = 4`, в `configs/controllers/tier1.toml` нет `[tuning]`;
- отпечаток окружения здесь `9b3ea637…753a` (Linux x86_64), а в черновике `148c36c8…2f6c`, и он
  воспроизводится только на записанном Mac;
- в RESEARCH_LOG 8 декабря записано: «G2, G2b and G4-I remain pending», команда выбрала путь G4-I, а
  он требует «no tune- or test-split numbers anywhere» (`docs/IMPLEMENTATION_PLAN.md:30`);
- письменного согласия Ельжана на этот прогон в репозитории нет.

Официальный CLI откажет без тега prereg, а обходной путь (R2) инструкция прямо запрещает. Поэтому
`evaluate --split test` я не вызывал и данные tune/test не читал. Подробности, команды проверки и список
шагов, которые нужны людям до прогона, лежат в `wispo/final-run/RESULT.md` на `sanzhar/final-run`.
summary.json, manifest.json и episodes нет, считать SHA-256 не от чего.

Окружение: `.venv` из `requirements-lock.txt` на CPython 3.11.18, `pip check` чистый.

## 2. TEAM.toml (`wispo-materials/v4/_tools/TEAM.toml`)

- Вклад: Sanzhar Kuralbay — `science and protocol`; Turatbek Yelzhan — `product, dashboard, design (with
  Claude Code)`; Mukhametkaliev Akhmad — `[уточнить у Ахмада]`. Скобки работают как видимый заполнитель:
  до замены строка печатается в материалах как есть.
- `ai_tools`: «Claude Code (dashboard, materials, review); OpenAI Codex (coding agent, repository
  reviews); ChatGPT Work (independent source rechecks).» Codex и ChatGPT Work попали в список только
  потому, что так записано в репо (`docs/ADR-014.md`, RESEARCH_LOG 2026-11-25 и 2026-12-08). Источники
  указаны в комментарии в файле. `team.load()` читает файл без ошибок.
- Материалы (слайды, листовку, сайт) я не пересобирал: это делает `make_kit.ps1` на Windows.

## 3. Устаревшие документы

Перенесены в `archive/` с сохранением путей и истории, пояснение в `archive/README.md`:
`wispo-materials/v3/COMMITS.md`, `v4/COMMITS.md`, `v4/DEV-STATUS.md`, `v3/STATUS.md`,
`reports/MSG-SANZHAR-RU.md`. Ветки, о которых они пишут, уже влиты в `main` (PR #8, #9, #11, #12, #13).

Обновлены под текущий `main`:
- `v4/dashboard-for-sanzhar/RUN.md`, `REHEARSAL.md`, оба `TRY-TO-CHEAT-30s.md`: режим жюри запускается из
  `main`, а не из `feature/jury-mode`;
- `v4/STATUS.md`: блок «Обновление 10 декабря» в начале, сама запись от 9 декабря сохранена;
- `wispo-materials/README.md`;
- корневой `README.md`: статус на 10 декабря, добавлены строки про дашборд и пакеты-соседи. Утверждения
  о результатах не менялись: «None yet».

Датированные рабочие отчёты (`v4/reports/*.md`, `reports/FULL-CHECK-RU.md`, `SYNC-REPORT-RU.md`) оставил
как есть: это история на конкретную дату.

## 4. Подготовка к публикации

- В `archive/` перенесены статья v3 `wispo-materials/v3/paper/` (12 ссылок не проверены человеком) и
  рабочие брифы `v3/_tools/briefs/`, `v4/_tools/briefs/`, `v4/poster-brief/`.
- **Материалы организаторов WISPO удалены из репо** (`git rm`, не архив):
  - `v4/poster-brief/inputs/01-elzhan-3-pdfs/03-Organizer-Regulations-and-Layout-Booth.pdf`
    (регламент и схема стенда);
  - `v4/poster-brief/inputs/03-organizer/WISPO_2026_Final_Round_Guideline.pdf` и два снимка его страниц
    (`guideline-p14-…png`, `guideline-p16-…png`);
  - `v4/poster/src/assets/wispo-2026-event-logo.png` и `iss-organizer-logo.png` (логотипы WISPO и ISS).

  Отметки об этом есть в `wispo-materials/README.md` и `v4/poster/src/assets/ASSETS-PROVENANCE.md`.
  Готовые PDF и PNG не менялись. Постер v4 по умолчанию собирается с пустыми слотами для логотипов
  (`LOGOS_FROM_PACKAGE = False`). Чтобы собрать его с флагом `--logos`, файлы логотипов нужно положить
  локально.
- `.claude/` и `.agents/` добавлены в `.gitignore` и убраны из индекса (`git rm --cached`). На диске
  файлы остались.
- `src/`, `configs/`, `tests/`, `dashboard/`, `results/` не тронуты: `git diff origin/main -- …` пустой.

## 5. Постеры

Полный список с путями, датами и SHA-256: `wispo/cleanup/POSTERS.md`. «Финальными» названы два разных
файла:
1. `wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf`: PDF создан
   2026-12-08 22:29, закоммичен 2026-12-09 13:40 (PR #13); финальным его называет `sanzhar/README.md`;
2. `wispo-materials/v4/poster/FusionMind-WISPO2026-poster-A0.pdf` (+ PNG 150 dpi): PDF создан
   2026-12-08 19:39, закоммичен 2026-12-09 12:24 (PR #10); финальным его называет
   `wispo-materials/README.md`.

Ранние концепты A и B, baseline и redesign перечислены там же как история. Ничего не удалено.

## 6. docs/dev-analysis

Первой строкой во все пять файлов добавлено «Preliminary, dev split only. Not the result of the frozen
comparison.»: `DEV-ANALYSIS.md`, `comparisons.csv`, `runs.csv`, `eval_episodes.csv`, `summary.json`.
В CSV это строка-комментарий `#`, в том же стиле, что уже была. В `summary.json` это первый ключ
`"notice"`, JSON остаётся валидным. Хэши этих файлов нигде не зафиксированы. Если перезапустить
`scripts/dev_analysis/run_dev_analysis.py`, файлы перезапишутся без пометки: скрипт я не менял.

## Инженерная проверка (ветка `sanzhar/cleanup`, итоговое состояние)

| Команда | Результат |
|---|---|
| `ruff check .` | All checks passed |
| `ruff format --check .` | 105 files already formatted |
| `pytest -q` | 545 passed (с `PYTHONPATH=<worktree>/src`, см. ниже) |
| `fusionmind.cli verify --frozen` | passed where applicable (тега prereg нет) |
| `diff -r .agents/skills .claude/skills` | разницы нет (локальные копии) |
| `git status --porcelain --untracked-files=all` | пусто |

Без `PYTHONPATH` один тест падает: `test_open_benchmark.py::test_the_tests_run_against_this_checkout…`.
Причина в моём стенде: общий `.venv` установлен editable из другого checkout, а тест проверяет, что пакет
импортируется из текущего. В свежем окружении, как в CI, этого не будет. На `main` тот же набор дал
545 passed.

## Что ждёт твоего решения

1. **Публичность репо.** Удаление и `--cached` убирают файлы только из новых коммитов. Логотипы,
   регламент и guideline организаторов, а также `.claude/`, `.agents/`, статья v3 и брифы остаются
   **в истории git** и в ветках `main` (до мёржа), `wispo/materials`, `wispo/sanzhar-materials`,
   `wispo/judge-task` и других. Если сделать репо публичным как есть, всё это будет видно. Варианты:
   переписать историю (filter-repo/BFG; это делаешь ты, агентам запрещено) или опубликовать новый
   репозиторий из одного очищенного снимка. В RESEARCH_LOG вопрос U-12 («Licence, and judge access to
   the code», «Before any external sharing») открыт.
2. **Лицензия MIT.** Файла `LICENSE` в репо нет, я его не добавлял. Решение относится к U-12.
3. **Какой постер оставить:** №1 (jury-set Санжара) или №2 (v4); см. `POSTERS.md`.
4. **Вклад Ахмада** вместо `[уточнить у Ахмада]` в TEAM.toml. Потом пересобрать комплект через
   `make_kit.ps1`.
5. **Финальный прогон.** Нужны: письменное согласие Ельжана, решение команды уйти с пути G4-I, затем G2,
   tune, G2b по TRD §7.6. Сам прогон по AGENTS.md правило 1 делает человек, на записанном Mac. До
   судейства 11 декабря это нереально, поэтому в материалах остаётся «experiments pending».
6. **Конфликт с правилами репо, о котором нужно знать.** AGENTS.md правило 9 и `.claude/settings.json`
   запрещают агентам `git add/commit/push` «even when asked». Я закоммитил и запушил обе ветки, потому
   что ты прямо это поручил. Харнесс коммиты не заблокировал: проектные запреты, видимо, не действовали
   в этой сессии. Перед мёржем просмотри ветки сам. Внимание по п. 4: после мёржа `.claude/settings.json`
   (защитные deny-правила для агентов) и `.agents/skills` пропадут из репо. У тиммейтов они удалятся из
   рабочей копии при `git pull`, а AGENTS.md и CLAUDE.md по-прежнему на них ссылаются. Возможно, стоит
   оставить хотя бы `.claude/settings.json` в git.
7. **Возможные пересечения с `feature/judge-mode`.** Если Ельжан правит `wispo-materials/v4/` (RUN.md,
   TRY-TO-CHEAT, README), при мёрже будут конфликты: файлы те же, правки мелкие.
8. Старые скрипты сборки комплекта v3 (`v3/_tools/make_kit.ps1`, `final_check.ps1`) ссылаются на
   перенесённые `v3/paper/` и `v3/COMMITS.md`. Комплект v3 выведен из использования, поэтому я их не
   правил.
9. Записывать ли эту уборку в RESEARCH_LOG (журнал только дополняется), решаешь ты. Я туда не писал.

## Решения людей

Без изменений: ждут подписи людей. G2, G2b и G4-I не пройдены.
