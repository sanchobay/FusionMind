# Запасные ролики дашборда (v4)

## Ролики лабы для QR-сайта (10 декабря)

Записаны 10 декабря с лабы ветки `wispo/integration` (`ec8cb20`): `python dashboard/run_lab.py --headless`, светлая тема, 1920×1080, без звука, H.264 (crf 23, 30 кадров/с, `+faststart`). Записывается только страница в headless Chromium; указатель нарисован скриптом. Запросы не к `localhost:8502` блокируются: заблокировано 0. Скрипт: `v4\_tools\record_lab.js` (Node Playwright). Данные лабы выдуманные (плашка «demonstration · made-up data · not evidence»); в шаге 3 — практический прогон (плашка «exploratory · dev split · not evidence»).

### Lab-steps-1-3.mp4

43,4 с, 1,3 МБ. Шаг 1 «Rig it»: ползунок попыток Method A (50 → 96), «score on the cases it was tuned on», «keep only the luckiest run» — каждый раз CAUGHT и нарушенное правило. «see the fair re-run» → шаг 2: «No practical difference». «next: the certificate» → шаг 3: «random search (the bench's example)» → «Every file matches the certificate» → «change one byte» → CHECK FAILED, «Change detected in openbench-diagnostics.csv.» → «undo the change» → снова совпадает.

### Lab-check-your-own.mp4

29,8 с, 0,9 МБ. Шаг 4 «Check your own», примеры из `dashboard/examples/`: «a fair comparison» (`fair.csv`) → FAIR, «No practical difference»; «more tries for one» (`extra-budget.csv`) → CAUGHT, «Method A used 1000 tries, Method B 100 (rows 3–242, 243–482)»; «scored on tuning data» (`scored-on-tuning-data.csv`) → CAUGHT, «Method A is scored only on cases it was tuned on (rows 3–42)»; раскрыто «More detail: what the judge found»; снова FAIR.

На сайте они заменили `offline-demo.mp4` и `try-to-cheat.mp4` (`build_site.py`: `STEPS_FILM`, `CHECK_FILM`). Ролики ниже не удалены: на них ссылаются слайды, памятка и речь.

## Ролики 9 декабря

Записаны 9 декабря с вида для жюри ветки `feature/jury-mode` (рабочая копия `C:\Projects\FusionMind-wt\feature\jury-mode`, без `FM_DASHBOARD_MODE`), после переделки «Try to cheat» по чек-листу Санжара (D-070). 1920×1080, светлая тема, без звука. Записывается только страница в браузере без окна (headless Chromium), не рабочий стол; указатель нарисован скриптом, чтобы были видны нажатия. Запросы не к localhost заблокированы и посчитаны. Инструменты: `v4\_tools\build\dashboard\film\record.ps1` и `record_cheat.py` (обёртка над `v4\_tools\record_jury.py`, сам он не менялся).

## Fallback-try-to-cheat.mp4

30,0 с, 0,91 МБ. Пять шагов чек-листа, одна оранжевая кнопка. Время — когда нажатие попадает в кнопку (точно: 3,4; 8,5; 17,5; 21,4; 25,4 с).

| Время | Кнопка (на экране строчными) | Что пишет экран |
|---|---|---|
| 0 с | — | старт: эталон `manifest.json 38de…6f35`, список файлов, «Copies of the practice run are checked against this reference, one step at a time.» |
| 3 с | check an unchanged copy | «Unchanged practice copy: matches the reference.» |
| 8 с | add one newline to the episode file | «Change detected in a practice file», «Edited practice copy: episode file fingerprint mismatch.», фраза «Say:» чек-листа; отпечаток был 3c58…96a4, стал 3b19…111b |
| 17 с | make the episode file unreadable | «Verification could not finish: the episode file cannot be read.» (на Windows: «a folder put in its place») |
| 21 с | remove the episode file | «Verification could not finish: the episode file is missing.» |
| 25 с | restore the copy from the original | «Restored practice copy: matches the reference.», «The temporary folder is deleted.» |
| 30 с | конец | на кнопке «start again» |

`Fallback-try-to-cheat.png` — кадр через 3 секунды после шага с переводом строки: несовпадение, файл назван.

Если ролик показывают вместо живого экрана, первая фраза: «This is a recording of the same check, on practice data.»

## Fallback-bench.mp4

26,0 с, 0,75 МБ. Overview, затем стенд «Break the controller» с одним регулятором (legacy), без запуска; указатель показывает подсказки двух ползунков. `Fallback-bench.png` — стенд, как он открывается.

## Проверки при записи

Слова на экране читались со страницы каждые 1,5 с и на каждой отметке; списки лежат в `v4\_tools\build\dashboard\film\` (`*-screens.txt`, `*-wordcheck.txt`), кадры для просмотра — в `film\frames\`.
