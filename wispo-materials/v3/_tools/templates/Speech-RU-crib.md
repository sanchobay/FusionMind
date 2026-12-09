# Шпаргалка к выступлению (версия 3)

Для Ельжана. Английский текст лежит в `Speech-1min.md` и `Speech-3min.md`. Здесь: что значит каждая часть, какую фразу держать в голове, где остановиться и куда показать.

<!-- if: pending -->
Состояние: результата пока нет. Финальное сравнение не проводилось. Победителя не называем.
<!-- end -->
<!-- if: result -->
Состояние: финальная проверка проведена [date of test]. Числа на слайде 9 Санжар сверяет с прогоном до выступления. С числами речь выходит дольше, чем показывает счёт слов: читай их медленно.
<!-- end -->

@COUNTS@

## Что изменилось после версии 2

- Главная мысль новая: честное и проверяемое сравнение, которое ловит результаты, выбранные задним числом, и подправленные файлы. Она стоит на слайде 1 и звучит в обеих речах.
- Слайд 2 новый: четыре нечестных способа выиграть. Слайды 5, 6, 7 и 8 отвечают на них по очереди.
- Слайд 8: вместо «живой иллюстрации» показ «Try to cheat». Член жюри сам меняет одно число, проверка файлов это ловит.
- Слайд 9: статус, пока результата нет, или результат, если финальная проверка проведена.
- Слайд 10: кроме следующих шагов, три пробные работы: свой поиск на стенде, третий поиск, модель сложнее.
- На дашборде управляемая величина теперь называется «output».

## Фразы, которые нельзя пропустить

| Фраза | Смысл |
|---|---|
| Our title names a long-term direction. | Название это дальняя цель, а не то, что уже сделано. |
| a fair, checkable comparison of two ways to tune a controller | Наш вклад: честное и проверяемое сравнение двух способов настройки регулятора. |
| No plasma, reactor or engine is simulated. | Плазму, реактор и двигатель мы не моделируем. |
<!-- if: pending -->
| The rules are written but not signed, so the final comparison has not been run. | Финального сравнения пока нет. Говорим сами, не ждём вопроса. |
| We will report the outcome, whatever it is. | Сообщим любой итог, даже если разницы не будет. |
<!-- end -->
<!-- if: ce-better -->
| This is tracking error on a one-equation model, nothing more. | Результат только про ошибку слежения на модели из одного уравнения. Шире ничего не утверждаем. |
<!-- end -->
<!-- if: grid-better -->
| The simpler search did better here, and we say so. | Здесь простой поиск оказался лучше, и мы говорим это прямо. |
<!-- end -->
<!-- if: no-difference -->
| No difference is also a result. | «Разницы нет» это тоже результат. |
<!-- end -->
<!-- if: unclear -->
| By rules fixed in advance, we name no winner. | По правилам, закреплённым заранее, победителя не называем. |
<!-- end -->
<!-- if: result -->
| The comparison is done, in the order we fixed. | Сравнение проведено в том порядке, который мы закрепили заранее. |
<!-- end -->

## Речь на 1 минуту

| Часть | Ключевая фраза | Смысл | Пауза, жест |
|---|---|---|---|
| 1. Привет | We are FusionMind, from Kazakhstan. | Кто мы. | Взгляд на жюри, пауза один вдох. |
| 2. Название | This is one early step: we simulate no plasma and no engine. | Название это дальняя цель. Наша работа это один ранний шаг, плазму и двигатель мы не моделируем. | Спокойно, без оправданий. Пауза. |
| 3. Вклад | We built a fair, checkable way to test such a claim, on a one-equation model. | Любой может заявить, что его поиск выигрывает. Мы сделали честный и проверяемый способ это проверить, на модели из одного уравнения. | Главная фраза речи. Медленно, после неё пауза. |
<!-- if: pending -->
| 4. Два поиска | One search is a plain grid; the other, cross-entropy search, keeps its best tries and looks around them. | У регулятора три настройки. Первый поиск это простая сетка. Второй оставляет лучшие попытки и ищет рядом с ними. | На слове «three» показать три пальца. |
| 5. Честно и проверяемо | Checkable means: change one number in a saved file, and our check catches it. | Честно: бюджет одинаковый, правила до проверки. Проверяемо: измени одно число в сохранённом файле, и проверка это поймает. | Две фразы, между ними пауза. |
| 6. Статус | The final comparison is not run yet: the rules are not signed. | Стенд готов, 331 тест проходит. Финального сравнения нет: правила не подписаны. | Последнюю фразу медленно: «a method you can check, not a winner». |
<!-- end -->
<!-- if: result -->
| 4. Два поиска | We compared two searches for a controller's settings: a plain grid and cross-entropy search. | Мы сравнили два поиска настроек регулятора: простую сетку и поиск методом кросс-энтропии. | Одна фраза, без спешки. |
| 5. Честно и проверяемо | Checkable means a changed file is caught. | Честно: бюджет одинаковый, правила до проверки. Проверяемо: изменённый файл будет замечен. | Две фразы, между ними пауза. |
<!-- end -->
<!-- if: ce-better grid-better no-difference -->
| 6. Результат | One final test, on [n cases] unseen cases. | Одна финальная проверка на новых случаях. Дальше итог, медиана разницы и интервал. | Числа читать медленно. После фразы с итогом пауза один вдох. |
<!-- end -->
<!-- if: unclear -->
| 6. Результат | One final test, on [n cases] unseen cases. | Одна финальная проверка на новых случаях. Вопрос она не решила, следующая фраза называет причину. Победителя не называем. | После фразы «It does not settle the question» пауза один вдох. |
<!-- end -->

Если у жюри после этого есть время, спросить: «Would you like to try to cheat our file check? It takes thirty seconds.»

## Речь на 3 минуты, по слайдам

| Слайд | Смысл | Фраза, которую держать в голове | Куда показать, где пауза |
|---|---|---|---|
| 1. Титул | Кто мы. Название это направление. Мы сделали один ранний шаг: честное и проверяемое сравнение. Оно ловит результаты, выбранные задним числом, и подправленные файлы. | one early step | Показать панель «what we built» и строку статуса под ней. Пауза после «long-term direction». |
| 2. Проблема | Любой может заявить, что его поиск выигрывает. Нечестных способов выиграть четыре: больше попыток, уже виденная проверка, лучший из многих прогонов, подправленный файл. У стенда есть ответ на каждый. | four unfair ways to win | Цифры 1, 2, 3, 4 по очереди, по одной на каждый способ. |
| 3. Вопрос | Регулятор держит величину на цели. Настроек три. Какой поиск найдёт их лучше: сетка или кросс-энтропия. | a plain grid, or cross-entropy search? | Три ползунка, затем две карточки поисков. Пауза после вопроса. |
| 4. Модель | Модель маленькая намеренно. Регулятор сравнивает цель и измерение и даёт команду, ограниченную и с задержкой. Остальное делает одно уравнение. | No plasma, reactor or engine is simulated. | Пальцем по кругу: target, controller, limit + delay, model, output и обратно по measurement. |
| 5. Два поиска | Ответ на «больше попыток»: бюджет одинаковый. Сетка пробует настройки равномерно. Второй поиск пробует группу, оставляет лучшие и ищет рядом. | the same number of tries, the same inputs and the same score | Слева ровные точки, справа точки сжимаются. Знак «=» посередине. |
<!-- if: pending -->
| 6. Порядок | Ответ на «уже виденную проверку» и «лучший из многих прогонов»: порядок. Правила до настройки, настройки до финальной проверки. Проверка одна, на случаях, которых методы не видели. Второй запуск был бы виден в журнале. | A second run would show in the log. | Шаги 1–4 слева направо. Оранжевая метка: «today: written, not signed». |
<!-- end -->
<!-- if: result -->
| 6. Порядок | Ответ на «уже виденную проверку» и «лучший из многих прогонов»: порядок. Правила закрепили до настройки, настройки до финальной проверки. Проверка прошла один раз, на случаях, которых методы не видели. | A second run would show in the log. | Шаги 1–4 слева направо. Оранжевая метка: «today: all four steps done, in this order». |
<!-- end -->
| 7. Проверки | Три вещи уже работают: 331 тест, точный повтор на том же компьютере, проверка файлов. | And a changed file is caught. | Три показания: 331, 1 и знак «=». Число пар не называть. |
| 8. Try to cheat | Последнюю проверку жюри может попробовать само: изменить одно число в учебной копии пробного прогона. Проверка файлов копию отклонит. | It takes thirty seconds. | Слева изменённое число, справа «Rejected». Если жюри согласно, перейти в дашборд: см. ниже. |
<!-- if: pending -->
| 9. Статус | Стенд готов. Правила написаны, но не подписаны, поэтому финального сравнения нет. Мы не торопились: правила, выбранные после результата, мало что значат. | a method you can check, not a winner | Три лампы статуса сверху вниз, потом три ограничения справа. Пауза. |
| 10. Дальше | Подпишем правила, один раз настроим оба поиска, один раз проведём проверку. Сообщим любой итог. Потом стенд открывается: можно подключить свой поиск. Третий поиск и модель сложнее начаты как пробная работа. | whatever it is | Шаги 1–4, потом панель «after it · already started». Дату не называть, пока её нет. После «Thank you» молчать и ждать вопроса. |
<!-- end -->
<!-- if: result -->
| 9. Результат | Итог одной финальной проверки на новых случаях: фраза с итогом, медиана разницы, интервал 95%, сбойные прогоны. Как читать вслух, см. ниже. | The result, on [n cases] unseen cases. | Сначала заголовок слайда, потом число слева, интервал справа, строка про сбойные прогоны. После фразы с итогом пауза. |
| 10. Дальше | Сравнение проведено в том порядке, который мы закрепили. Дальше стенд открывается: можно подключить свой поиск. Третий поиск и модель сложнее начаты как пробная работа, это не доказательство. | exploratory work, not evidence | Панель «after it · already started» и подпись под ней. После «Thank you» молчать и ждать вопроса. |
<!-- end -->

<!-- if: result -->
## Как читать слайд 9 вслух

| Что на слайде | Как сказать | Смысл |
|---|---|---|
<!-- end -->
<!-- if: ce-better -->
| Заголовок | Cross-entropy search gave lower tracking error than the equal-budget grid search. | Меньшая ошибка у поиска методом кросс-энтропии, бюджет одинаковый. |
<!-- end -->
<!-- if: grid-better -->
| Заголовок | The equal-budget grid search gave lower tracking error than cross-entropy search. | Меньшая ошибка у сетки, бюджет одинаковый. |
<!-- end -->
<!-- if: no-difference -->
| Заголовок | We found no practical difference in tracking error between the two searches. | Практической разницы в ошибке между поисками нет. |
<!-- end -->
<!-- if: unclear -->
| Заголовок | It does not settle the question. [unclear reason] | Проверка вопрос не решила. Вторая фраза называет причину. |
<!-- end -->
<!-- if: result -->
| Число слева | The median difference is [IAE diff] | Медиана разницы ошибки: кросс-энтропия минус сетка. Ниже нуля: ошибка меньше у кросс-энтропии. Выше нуля: меньше у сетки. |
<!-- end -->
<!-- if: ce-better grid-better unclear -->
| Интервал справа | the 95% interval runs from [CI low] to [CI high] | Диапазон, в котором лежит разница с учётом неопределённости. |
<!-- end -->
<!-- if: no-difference -->
| Интервал справа | the whole 95% interval, from [CI low] to [CI high], is inside our margin | Весь интервал лежит внутри границы практической разницы. Саму границу вслух не называем, она написана на слайде. |
<!-- end -->
<!-- if: result -->
| Сбойные прогоны | Failed runs: [failures C] for cross-entropy search, [failures B] for the grid. | Сколько прогонов не удалось у каждого поиска. Говорим всегда, даже если нули. |
<!-- end -->
<!-- if: ce-better -->
| Последняя фраза | This is tracking error on a one-equation model, nothing more. | Только ошибка слежения, только эта модель. |
<!-- end -->
<!-- if: grid-better -->
| Последняя фраза | The simpler search did better here, and we say so. | Простой поиск здесь лучше, говорим прямо. |
<!-- end -->
<!-- if: no-difference -->
| Последняя фраза | No difference is also a result. | «Разницы нет» это тоже результат. |
<!-- end -->
<!-- if: unclear -->
| Последняя фраза | By rules fixed in advance, we name no winner. | Победителя не называем. |
<!-- end -->
<!-- if: result -->

Как читать числа:

- Число ниже нуля читается со словом «minus»: «minus zero point eight three». Это пример чтения, а не результат.
- «95%» читается «ninety-five percent». «331» читается «three hundred thirty-one».
- Числа читать медленно. После фразы с итогом остановиться на один вдох.
<!-- end -->
<!-- if: unclear -->
- Если у интервала нет нижнего или верхнего конца, не читай его как диапазон. Скажи: «the 95% interval has no lower end» (или «no upper end»).
<!-- end -->

## Try to cheat: что сказать и что делать, если дашборд не запустился

Сценарий по секундам лежит в `demo\TRY-TO-CHEAT-30s.md`. Здесь коротко. Вслух говорятся строки со знаком `>`.

> This is a saved practice run. Every file has a fingerprint on record.

> Please change one saved number. Any number you like.

> Now we run the file check.

> Rejected. The file no longer matches its fingerprint. Here is the old value, and here is yours.

> The real files were only read. This was a copy, and it is deleted.

Если спросят, можно ли обойти проверку, ответь сам и сразу:

> Yes. Someone who also rewrites the summary and the fingerprints passes this file check. The project's change history would still show the edit.

Если, глядя на число на экране, спросят, какой поиск лучше:

<!-- if: pending -->
> We do not know yet. A handful of practice cases is too few to tell. The final comparison has not been run.
<!-- end -->
<!-- if: result -->
> We do not compare on practice data: a handful of cases is too few to tell. The comparison is the one final test, on unseen cases.
<!-- end -->

Если дашборд не запустился, по порядку:

1. Ролик `demo\Fallback-try-to-cheat.mp4`. Первая фраза: «This is a recording of the same check, on practice data.» Остальные строки и секунды для них записаны в `demo\README.md`.
2. Офлайн-страница из пакета Санжара: `02-Offline-demo\Open-offline-demo.html`, кнопка «Artifact integrity». Там запись проверки, а не запуск сейчас. Сказать: «This is the recorded output of our file check. We added one blank line to a copy of a saved practice run. The check rejected it: the file no longer matched its fingerprint.» Кнопку «Same-host replay» не нажимать: на том экране стоит число пар, которое Санжар не подтвердил.
3. Если нет ни ролика, ни страницы: остаться на слайде 8 и сказать его текст.

## Трудные слова

| Слово | Как читать |
|---|---|
| comparison | кемпЭрисон |
| checkable | чЕкебл |
| afterwards | Афтервордз |
| cross-entropy | крос Энтропи |
| controller | контрОулер |
| measurement | мЕжермент |
| synthetic | синтЕтик |
| fingerprint | фИнгерпринт |
| exploratory | иксплОретори |
| unseen | ансИн |
| budget | бАджит |
| 331 | three hundred thirty-one |
<!-- if: result -->
| median | мИдиэн |
| interval | Интервл |
| margin | мАрджин |
| tracking error | трЭкинг Эрор |
| 95% | ninety-five percent |
<!-- end -->

## Чего не говорить

<!-- if: pending -->
- Что какой-то поиск лучше. Мы этого не знаем.
- Дату финальной проверки, пока Санжар её не назвал и вы оба её не утвердили.
- Плановые числа (сколько случаев в финальной проверке, сколько попыток у поиска), пока Санжар не разрешил.
- Что правила подписаны или что стенд «pre-registered». Правила написаны, не подписаны.
<!-- end -->
<!-- if: result -->
- Итог другими словами, чем на слайде 9. Он всегда идёт со словами «tracking error».
- Что результат верен для других моделей, другого бюджета или настоящего устройства.
- Числа, которых нет на слайде 9.
<!-- end -->
- «Cannot be cheated», «tamper-proof», «guarantee». Проверка ловит изменённый файл, и только это.
- Сколько пар прогонов совпало. Говорим без числа: «repeated synthetic runs give identical files».
- Слова из запретного списка проекта: AI-powered, AI controller, machine learning, neural network, validated, realistic, breakthrough, first, fusion engine simulator.
- Слово «AI» про наш метод или регулятор. Разрешена одна фраза, она в ответе 4 в `qa\Jury-QA.md`.
- Слова thrust и Mars как утверждения. На дашборде написано «output», а у картинки с Марсом стоит подпись «Illustrative example. The mission is not simulated; only the controller's response is real.»
- Что пробные работы (свой поиск, третий поиск, модель сложнее) что-то доказывают. Это «exploratory», не доказательство.
- Что проверку на офлайн-странице или в ролике запускали сейчас. Там запись.

## Если сбился

- Остановиться, вдохнуть, сказать следующую фразу. Не извиняться.
<!-- if: pending -->
- Запасная фраза: «The short version: the bench is built, and the final comparison is not run yet.»
<!-- end -->
<!-- if: result -->
- Запасная фраза: «One final test, on unseen cases. Tracking error only.»
<!-- end -->
- На вопрос без ответа: «We have not tested that. What we can show today is the method and its checks.»

## Если времени мало

В трёхминутной речи можно убрать вторую и третью фразы слайда 4 (про контур) и последнюю фразу слайда 8. Смысл не теряется.

## Источники

- `Speech-1min.md`, `Speech-3min.md`: английский текст и счёт слов. Сценарий показа: `demo\TRY-TO-CHEAT-30s.md`.
- Откуда взят каждый факт: `SOURCES.md` в папке выше, `SOURCES-v2.md`, `SOURCES-v3.md` и `reports/texts-sources.md`. Номера те же, что в речах.
- Для этой шпаргалки дополнительно: V04 и V08 (показ «Try to cheat» и его предел), T13 (что показать, если дашборд не запустился), T04 и T12 (как читать результат), T11 («output» и подпись у Марса), T01 (одна разрешённая фраза), N05 (число пар не названо), F23 (кнопки офлайн-страницы), F42 (запретные слова).
