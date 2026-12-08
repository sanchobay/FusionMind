# Запасные ролики дашборда (вид для жюри)

Два ролика нового дашборда на случай, если живой показ не запустится. Только страница браузера, 1920×1080, светлая тема, без звука.

| Файл | Что в нём | Длина | Когда показывать |
|---|---|---|---|
| `Fallback-try-to-cheat.mp4`, кадр-превью `Fallback-try-to-cheat.png` | Экран «Try to cheat». Печать «SEALED». Выбран случай 3, в его поле по одному знаку вводится 5.2. Нажата «run the file check». С 15-й по 27-ю секунду на экране ответ «SEAL BROKEN · REJECTED» и строка «Changed»: старое значение 10.5241 и новое 5.2. Нажата «put the sealed copy back», до конца снова «SEALED». | 31 с | Дашборд не открылся, а пора показывать «Try to cheat». |
| `Fallback-bench.mp4`, кадр-превью `Fallback-bench.png` | Несколько секунд Overview, затем стенд «Break the controller» с одним регулятором «Legacy controller (unchanged)» и меткой `dev split · illustrative · not evidence`. Указатель показывает регулятор и подсказки двух ползунков. Прогона в ролике нет. | 26 с | Дашборд не открылся, а нужно показать стенд. |

## Что говорить под «Try to cheat»

| Время в ролике | Что говоришь |
|---|---|
| 0 с | > This is a recording of the same check, on practice data. |
| 5 с | > We change one saved number in a copy. |
| 15 с | > Now we run the file check. |
| 18 с | > Rejected. The file no longer matches its fingerprint. Here is the old value, and here is the new one. |
| 27 с | > The real files were only read. This was a copy, and it is deleted. |

## Как сняты

8 декабря 2026 года командой `powershell -NoProfile -ExecutionPolicy Bypass -File v3\_tools\record_jury.ps1 -Film cheat` (и `-Film bench`). Скрипт запускает дашборд из ветки `feature/jury-mode` в виде для жюри и снимает страницу headless-браузера (Playwright и ffmpeg). Ни в одном ролике два поиска не сравниваются: на экране один регулятор и его отдельные сохранённые значения.

Оба ролика сняты до финальной проверки: внизу экрана написано «experiments pending». Когда результат вставлен в комплект, ролик стенда не показывать; «Try to cheat» показывать можно, проверка файлов та же.
