# «Try to cheat»: показ за 30 секунд (v4)

Посетитель меняет одно сохранённое число в демонстрационной копии сохранённого пробного прогона. Проверка файлов отклоняет копию: отпечаток не совпадает. Настоящие файлы только читаются.

Показ доказывает одно: изменённый файл будет замечен. Он ничего не сравнивает: на экране сохранённые значения одного пробного прогона, а не итог сравнения двух поисков.

Вслух, по-английски, говорятся только строки со знаком `>`. Надписи в кавычках написаны так, как на экране.

## До показа (две минуты)

1. Запусти дашборд в виде для жюри, как в v3 (из папки ветки `feature/jury-mode`):

   ```powershell
   $env:PYTHON = 'C:\Projects\FusionMind\.venv\Scripts\python.exe'; C:\Projects\FusionMind-wt\feature\jury-mode\dashboard\run_dashboard.ps1
   ```

2. Открой `http://localhost:8501/?screen=tamper`. Экран «Try to cheat», на дисплее печать «SEALED».
3. Во втором окне держи запасной ролик `demo\Fallback-try-to-cheat.mp4`.

## 30 секунд

| Время | Что делаешь | Что говоришь |
|---|---|---|
| 0 с | Показываешь экран «Try to cheat». | > This is a demo copy of a saved practice run. Every file has a fingerprint on record. |
| 6 с | Посетитель выбирает случай справа, вводит любое число в поле «new value for case …» и нажимает Enter. Кнопку «put the sealed copy back» пока не нажимать. | > Please change one saved number. Any number you like. |
| 14 с | Нажимаешь «run the file check». | > Now we run the file check. |
| 18 с | Показываешь печать «SEAL BROKEN · REJECTED» и строку «Changed»: старое число и новое. | > Rejected: the fingerprint does not match. Here is the old value, and here is yours. |
| 25 с | Нажимаешь «put the sealed copy back». Печать снова «SEALED». | > Now we put the sealed copy back. The real files were only read. |

Слов вслух: 60, это 28 секунд в темпе 130 слов в минуту.

## Если что-то пошло не так

- Посетитель не хочет печатать: нажми «change it for me» (число подставится само), потом «run the file check».
- Введено не число: экран ответит «That is not a number, so nothing was changed.» Скажи: «Any number, for example five point two.»
- Дашборд не открылся: включи ролик `demo\Fallback-try-to-cheat.mp4`. Первая фраза: «This is a recording of the same check, on practice data.» Остальные строки и секунды для них: `demo\README.md`. Если нет и ролика, останься на слайде 9 и скажи его текст.

## Если спросят, можно ли обойти проверку

Ответь сам и сразу (это вне 30 секунд):

«Yes. Someone who also rewrites the trusted record of fingerprints passes this check. That is why we also rely on the reviewed history and on teammate review.»

## Чего не говорить

- Что проверку нельзя обойти или что она что-то гарантирует. Она ловит изменённый файл, и только это.
- Ничего о том, какой поиск лучше, и никаких сравнений по числам на этом экране. Если спросят: «We do not know yet. Practice runs only exercise the tools; the comparison is the final test on unseen cases.»

## Sources

Package of 8 December, folder `WISPO-December-08-baseline\`; the screen steps follow kit v4, slide 9.

- One added newline rejected, the unchanged copy accepted, the originals untouched, a trusted record: `04-Team-only\December-07-Team-review\Engineering-evidence.md` lines 11 to 16.
- The check compares fingerprints with a trusted record; reviewed history and people matter too: `01-Jury-materials\Jury-Q-and-A.md` line 59, `01-Jury-materials\Speaker-notes.md` line 41.
- Practice runs only exercise the tools: `01-Jury-materials\Manuscript.md` line 47.
