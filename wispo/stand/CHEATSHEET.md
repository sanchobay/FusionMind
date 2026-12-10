# Шпаргалка стенда · Stand cheat sheet (one page)

Статус на 10.12.2026: правила написаны, но не заморожены; **итоговый защищённый прогон не проводился**. Числа сравнения не называть.
Status on 10 Dec 2026: rules drafted, not frozen; **the final protected run has not been run.** Say no comparison number.

## 30 секунд · 30 seconds

**RU.** Когда говорят «наш метод лучше», обычно нельзя проверить, честным ли было сравнение: могли дать одному методу больше попыток, проверить на тех же данных, на которых настраивали, или показать лучший из многих запусков. FusionMind — честный и проверяемый способ сравнить два метода настройки одного регулятора: одинаковый бюджет, отдельные проверочные случаи, сид заранее, правило решения записано до прогона, и у каждого файла есть отпечаток SHA-256. Показываем это на модели из одного уравнения; к термоядерной технике это не относится.

**EN.** When someone says "our method is better", you usually cannot check whether the comparison was fair: one method may have had more tries, been scored on the data it was tuned on, or shown only its best run. FusionMind is a fair, checkable way to compare two methods of tuning the same controller: equal budget, separate check cases, a seed fixed in advance, a decision rule written before the run, and a SHA-256 fingerprint on every file. Shown on a one-equation model; it says nothing about fusion hardware.

## Демо лабы · Lab demo (2–3 min)

| Шаг · Step | Что нажать · What to press | Что сказать · What to say |
|---|---|---|
| 1 Rig it | «give one method more tries», двигать ползунок · move the slider | RU: «A и B — один и тот же поиск. Разницу создаёт только обман — и судья его ловит.» EN: "A and B are the same search. The gap is made by the cheat, and the judge catches it." |
| 1 | «score on the cases it was tuned on», «keep only the luckiest run» | RU: «Три обычных способа подкрутить сравнение — три правила.» EN: "Three common ways to rig a comparison, three rules." |
| 2 The judge | «see the fair re-run» | RU: «По правилам разницы нет — как и должно быть.» EN: "By the rules: no practical difference, as it should be." |
| 3 Certificate | метод → «change one byte» → «undo» · pick a method → change one byte → undo | RU: «Один байт — и проверка падает, с именем файла.» EN: "One byte, and the check fails and names the file." |
| 4 Check your own | «more tries for one» → «scored on tuning data» → «a fair comparison» | RU: «Свой CSV тоже можно проверить: судья покажет правило и строки.» EN: "Bring your own CSV: the judge names the rule and the rows." |

Всё в лабе — выдуманные данные (плашка «demonstration · made-up data · not evidence»). · Everything in the lab is made-up data.

## «Что показал прогон?» · "What did the run show?"

| Исход · Outcome | RU (сказать) | EN (say) |
|---|---|---|
| Не проводился (сегодня) · Not run (today) | «Итоговый прогон ещё не проводился. Исход опубликуем любым.» | "The final run has not been run. We will publish the outcome whatever it is." |
| C практически лучше · C practically superior | «C дал меньшую ошибку слежения больше порога, без лишних отказов. Только на этом стенде.» | "C gave lower tracking error by more than the margin, with no more failures. On this bench only." |
| B2 практически лучше · B2 practically superior | «Сетка с тем же бюджетом оказалась лучше; гипотеза про C не подтвердилась — это тоже результат.» | "The equal-budget grid came out ahead; the hypothesis about C is not supported. That is a result too." |
| Практическая эквивалентность · Practical equivalence | «Разница меньше порога ±0,5: на этой задаче методы практически равны по слежению.» | "The difference is inside ±0.5: in tracking the methods are practically equivalent here." |
| Нет вывода · Inconclusive | «Правило не позволяет вывод (интервал задевает порог / много отказов). Говорим об этом прямо.» | "The rule does not allow a conclusion (interval touches the margin / too many failures). We say so." |

Точные формулировки: `wispo/results/RESULT-PAGE.md`. · Exact wording: `wispo/results/RESULT-PAGE.md`.

## Лаба без сети · The lab offline

Проверено 10.12: сервер лабы без интернета — все 4 шага работают; браузер — 0 внешних запросов, шрифты грузятся.
Checked 10 Dec: lab server with no internet — all 4 steps work; browser — 0 external requests, fonts load.

```powershell
cd C:\Projects\FusionMind
.venv\Scripts\python dashboard\run_lab.py
```

Открыть · open http://localhost:8502 (порт: `--port 8503`). Остановить · stop: Ctrl+C.
Один раз до стенда, с интернетом · once before the stand, online: `py -3.11 -m venv .venv`,
`.venv\Scripts\python -m pip install -r requirements-lock.txt`, `.venv\Scripts\python -m pip install -e . --no-deps`.
Проверка без сети: выключить Wi-Fi, запустить, пройти шаги 1–4. · Offline check: Wi-Fi off, start, walk steps 1–4.
Запасной вариант · fallback: `python dashboard\run.py` (jury dashboard) или видео на QR-сайте · or the films on the QR site.
