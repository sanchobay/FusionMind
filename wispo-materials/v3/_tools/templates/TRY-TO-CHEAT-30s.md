# «Try to cheat»: показ за 30 секунд

Член жюри меняет одно сохранённое число. Проверка файлов это ловит.

Показ доказывает одно: изменённый файл результата будет замечен. Он не показывает, какой поиск лучше: числа на экране это отдельные сохранённые значения одного регулятора в пробных случаях.

Вслух говорятся только строки со знаком `>`. Надписи в кавычках написаны так, как на экране: кнопки строчными буквами, печать заглавными.

## До выступления (две минуты)

1. Запусти дашборд. Пока ветка `feature/jury-mode` не слита, из её папки:

   ```powershell
   $env:PYTHON = 'C:\Projects\FusionMind\.venv\Scripts\python.exe'; C:\Projects\FusionMind-wt\feature\jury-mode\dashboard\run_dashboard.ps1
   ```

   После слияния хватит `dashboard\run_dashboard.ps1` из папки проекта.
2. Открой `http://localhost:8501/?screen=tamper`. Экран называется «Try to cheat», на дисплее печать «SEALED».
3. Во втором окне держи запасной ролик `demo\Fallback-try-to-cheat.mp4`.

## 30 секунд

| Время | Что делаешь | Что говоришь |
|---|---|---|
| 0 с | Показываешь экран «Try to cheat». | > This is a saved practice run. Every file has a fingerprint on record. |
| 5 с | Даёшь клавиатуру члену жюри. Он выбирает случай справа («case 1»–«case 4»), вводит любое число в поле «new value for case …» и нажимает Enter. Кнопка под полем становится «put the sealed copy back»: до конца её не нажимать. | > Please change one saved number. Any number you like. |
| 15 с | Нажимаешь оранжевую кнопку «run the file check». | > Now we run the file check. |
| 20 с | Показываешь печать «SEAL BROKEN · REJECTED» и строку «Changed»: старое число и новое. | > Rejected. The file no longer matches its fingerprint. Here is the old value, and here is yours. |
| 27 с | Нажимаешь «put the sealed copy back». Печать снова «SEALED». | > The real files were only read. This was a copy, and it is deleted. |

Слов вслух: 59. В темпе 130 слов в минуту это 27 секунд.

## Если что-то пошло не так

- Член жюри не хочет печатать. Нажми «change it for me» (число подставится само), потом «run the file check». Два нажатия ломают печать, одно нажатие «put the sealed copy back» её возвращает.
- Введено не число. Экран ответит «That is not a number, so nothing was changed.» Скажи: «Any number, for example five point two.»
- Дашборд не открылся. Включи запасной ролик `demo\Fallback-try-to-cheat.mp4`. Первая фраза: «This is a recording of the same check, on practice data.» Остальные строки и секунды для них записаны в `demo\README.md`. Что делать, если не открылся и ролик, написано в шпаргалке (`speech\Speech-RU-crib.md`).

## Если спросят, можно ли обойти проверку

Честный ответ стоит внизу того же экрана. Скажи его сам:

> Yes. Someone who also rewrites the summary and the fingerprints passes this file check. The project's change history would still show the edit.

## Чего не говорить

Не говори «cannot be cheated», «tamper-proof», «guarantee». Проверка ловит изменённый файл, и только это. Не сравнивай два поиска по числам на этом экране.

## Sources

V04 (экран «Try to cheat»: копия, одно изменённое число, отказ, время проверки, сохранённые файлы не тронуты), V08 (как обойти проверку: строка внизу экрана), F17 (изменённый файл замечен).
