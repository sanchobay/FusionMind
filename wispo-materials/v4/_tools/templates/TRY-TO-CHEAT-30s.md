# «Try to cheat»: показ за 30 секунд (v4)

Экран идёт по чек-листу Санжара (`Live-demo-review-checklist.md`): сначала неизменённая копия совпадает с эталоном; потом в копию добавляется одна пустая строка, и проверка показывает несовпадение отпечатка; дальше нечитаемый и удалённый файл (понятная ошибка) и восстановление копии. Настоящие файлы только читаются.

Показ доказывает одно: изменённый файл будет замечен. Он ничего не сравнивает и не даёт итога сравнения двух поисков.

Вслух, по-английски, говорятся только строки со знаком `>`. Надписи в кавычках написаны так, как на экране.

## До показа (две минуты)

1. Запусти дашборд из рабочей копии на `main` (режим жюри влит в `main`, PR #11; на Mac — как в `dashboard-for-sanzhar\RUN.md`; на этом ПК, если `C:\Projects\FusionMind` на `main`):

   ```powershell
   $env:PYTHON = 'C:\Projects\FusionMind\.venv\Scripts\python.exe'; C:\Projects\FusionMind\dashboard\run_dashboard.ps1
   ```

2. Открой `http://localhost:8501/?screen=tamper`. Экран «Try to cheat». Одна оранжевая клавиша ведёт по шагам.
3. Во втором окне держи запасной ролик `demo\Fallback-try-to-cheat.mp4`.

## 30 секунд

| Время | Что делаешь | Что говоришь |
|---|---|---|
| 0 с | Показываешь экран «Try to cheat». | > This is a demo copy of a saved practice run. |
| 4 с | Нажимаешь «check an unchanged copy». На экране «Unchanged practice copy: matches the reference.» | > The unchanged copy matches the reference. |
| 9 с | Нажимаешь «add one newline to the episode file». | > Now we add one newline to the episode file. |
| 13 с | На экране «Edited practice copy: episode file fingerprint mismatch.» | > This checker compares the file’s SHA-256 fingerprint with a value in a trusted manifest. The edited copy has a different fingerprint. |
| 24 с | Показываешь строку с пределами под экраном. | > It does not show who changed the file. The real files are only read. |

Слов вслух: 60, это около 28 секунд в темпе 130 слов в минуту.

После 30 секунд, если жюри интересно: шаги «make the episode file unreadable» и «remove the episode file» (экран: «Verification could not finish: …»), затем «restore the copy from the original» («Restored practice copy: matches the reference.») и «start again». Перед следующим посетителем всегда доведи до «start again».

## Если что-то пошло не так

- Дашборд не открылся: включи ролик `demo\Fallback-try-to-cheat.mp4`. Первая фраза: «This is a recording of the same check, on practice data.» Остальное: `demo\README.md`. Если нет и ролика, останься на слайде 9 и скажи его текст.

## Если спросят, можно ли обойти проверку

Ответь сам и сразу (это вне 30 секунд):

«Yes. Someone who also rewrites the trusted manifest passes this check. The check cannot establish who changed a file or prevent edits. That is why we also rely on the reviewed history and on teammate review.»

## Чего не говорить

- Что проверку нельзя обойти или что она что-то гарантирует. Она ловит изменённый файл, и только это.
- Ничего о том, какой поиск лучше. Если спросят: «We do not know yet. Practice runs only exercise the tools; the comparison is pending.»

## Sources

Package b of 8 December (`sanzhar-2026-12-08b`), folder `big\FusionMind-Final-Team-Review\`.

- The order of the steps, the wording to say, the scope limits: `Live-demo-review-checklist.md` lines 7 to 9.
- The screen wording: `Proposed-offline-wording.md` lines 7 and 8.
- One added newline rejected, the unchanged copy accepted: `03-Manuscript\source\Manuscript.html` line 236.
- The screen and its steps: kit v4, `reports\live-demo-checklist.md` and `dashboard-for-sanzhar\RUN.md`.
