# FusionMind: answers to the jury (v3)

State of this file: no result yet. The final comparison has not been run. No answer names a winner.

## How to use

- An answer is three to five short sentences. Say it, then stop and wait. One answer takes no more than 45 seconds.
- The English line marked `>` is what you say. The line `RU:` under it is the same answer in Russian, for learning.
- Who answers: **Sanzhar** takes science, rules and statistics. **Yelzhan** takes the dashboard, the design and the demo. General questions go to any teammate. If the named person is away, anyone may answer with the same words.
- If you do not know the answer, say: "We have not tested that. What we can show today is the method and its checks."
- Three terms used in every answer: "practice cases" are the few cases we build and demonstrate with (the label on slides and files calls them "dev split"); "unseen cases" are the cases of the final test; "budget" is the number of settings each search may try.

## Part 1. The eight hardest

The questions a jury is most likely to press on: the result, the title, the model, the limits of our checks, and who did the work. Question 1 depends on the state of the result.

### 1. Why is there no final result?

> The rules are written but not signed, so the final comparison has not been run. We did not rush it: rules chosen after a result would mean little. Our plan covered this case in advance: if the final test is not complete by the end of 3 December, we present the bench and say that the experiments are pending.

RU: Правила написаны, но не подписаны, поэтому финальное сравнение не проводилось. Мы не торопились: правила, выбранные после результата, мало что значат. Наш план заранее описал этот случай: если финальная проверка не завершена к концу 3 декабря, показываем стенд и говорим, что эксперименты ещё впереди.

Answers: **Yelzhan** · Facts: F24, F25, F14

### 2. Which search is better?

> We do not know yet. The final comparison has not been run, and a handful of practice cases is too few to tell. What exists today is the bench: the same budget for both searches, rules fixed before the test, and a file check. We will report the outcome, whatever it is.

RU: Пока не знаем. Финальное сравнение не проводилось, а нескольких пробных случаев мало, чтобы судить. Сегодня есть стенд: одинаковый бюджет, правила до проверки, проверка файлов. Итог сообщим любой.

Answers: **anyone** · Facts: F24, N03, F10, F14, F27

### 3. Your title promises AI and fusion propulsion. Are you not overpromising?

> The title names a long-term direction, and it is the name we registered. What we built is one early step: a fair, checkable comparison of two ways to tune a controller, on a one-equation model. We simulate no plasma, no reactor and no engine, and the status line on our title slide says so.

RU: Название говорит о дальнем направлении, и под ним проект зарегистрирован. Мы сделали один ранний шаг: честное и проверяемое сравнение двух способов настройки регулятора на модели из одного уравнения. Плазму, реактор и двигатель мы не моделируем, и это написано в строке статуса на титульном слайде.

Answers: **Yelzhan** · Facts: F01, F02, F03, F04, F05, V01

### 4. Where is the AI?

> In this project, the title's 'AI-driven optimization' refers to derivative-free optimization-based controller tuning. In plain words: a search tries a group of controller settings, keeps the best and looks around them. The tuning is implemented. Its evaluation on unseen cases has not been run, so today this part of the title is a planned step. What comes out is three numbers, not a trained model.

RU: В этом проекте слова названия «AI-driven optimization» означают настройку регулятора поиском без производных. Проще: поиск пробует группу настроек, оставляет лучшие и ищет рядом с ними. Настройка написана, но её оценка на новых случаях не проводилась, поэтому сегодня эта часть названия означает запланированный шаг.

Answers: **Sanzhar** · Facts: T01, F07, F08, F24, F42

The opening sentence is fixed by the project's wording rules. Say it exactly as written, and do not use that word for anything else in the project.

### 5. Your model is one equation. Where is the physics?

> The model is small on purpose: one equation with a delay, a limit on the command, and disturbances. It keeps the control problem and leaves out plasma, nozzle, heat and structure. All values are dimensionless, so we make no claim about a real device. What we study here is how to compare two searches fairly, not the device.

RU: Модель маленькая намеренно: одно уравнение с задержкой, ограничением команды и возмущениями. Она сохраняет задачу управления и не описывает плазму, сопло, нагрев и конструкцию. Все величины безразмерные, поэтому о реальном устройстве мы ничего не утверждаем.

Answers: **Sanzhar** · Facts: F12, F41, F05

### 6. What exactly does your bench catch, and what does it not catch?

> It is built against four unfair ways to win: more tries, a test seen before, the best of many runs, and an edited result file. It does not catch everything. A person who deliberately looks at the final cases early is not stopped: that is a procedure, not a lock. And someone who rewrites a result file together with its summary and fingerprints passes the file check.

RU: Стенд сделан против четырёх нечестных способов выиграть: больше попыток, уже виденная проверка, лучший из многих прогонов, подправленный файл результата. Всего он не ловит. Того, кто нарочно заглянет в финальные случаи раньше времени, он не остановит: это порядок работы, а не замок. И тот, кто перепишет файл вместе со сводкой и отпечатками, проверку файлов пройдёт.

Answers: **Yelzhan** · Facts: V02, V08, F15, T02

### 7. What if I change the number and the fingerprint as well?

> Then you get past the file check, and we say so. Someone who also rewrites the summary and the fingerprints passes this file check. The project's change history would still show the edit. So we also rely on that history, the log of attempts, exact repeats and a teammate's review. The file check is one safeguard among several, not a lock.

RU: Тогда проверку файлов вы пройдёте, и мы этого не скрываем. Тот, кто перепишет ещё и сводку с отпечатками, эту проверку проходит. Но правку покажет история изменений проекта, поэтому мы опираемся ещё на неё, на журнал попыток, точные повторы и проверку товарищем по команде.

Answers: **Yelzhan** · Facts: V08, F28, F16, F20, T03

### 8. Who did what? Did you use AI tools?

> Sanzhar leads the science: the model, the two searches and the test rules. Yelzhan leads the product side: the dashboard and the visual design. [name]: [role]. [name]: [role]. We used AI assistants to draft code, tests and text under written rules. They approve nothing, and only a person runs the final test. Each of us can explain our own part.

RU: Санжар ведёт науку: модель, два поиска и правила проверки. Ельжан ведёт продуктовую часть: дашборд и визуальный дизайн; [имя]: [роль]; [имя]: [роль]. Мы пользовались ИИ-помощниками для черновиков кода, тестов и текста по письменным правилам: они ничего не утверждают, а финальную проверку запускает только человек. Каждый может объяснить свою часть.

Answers: **everyone, one line each; Yelzhan starts** · Facts: F30, F32

## Part 2. Fifteen more

Question 9 depends on the state of the result.

### 9. Then why present a project without a result?

> Because the method can already be checked, and a comparison is worth only as much as its method. You can see the equal budget and the fixed order of steps, and you can try the file check yourself: change one saved number, and it is caught. We would rather show this honestly than show a rushed number.

RU: Потому что метод уже можно проверить, а сравнение стоит ровно столько, сколько стоит его метод. Равный бюджет и порядок шагов мы объясним, а проверку файлов можно попробовать самому: измените одно сохранённое число, и это будет замечено. Лучше честно показать это, чем число, полученное в спешке.

Answers: **any teammate** · Facts: F10, F14, F17, V04, F27

### 10. Why should we believe your result?

> You should not: there is no result to believe yet. What you can check today is the method: the same inputs and budget for both searches, a fixed order of steps, and files that reveal a change. You can try the file check yourself on our dashboard, on a demo copy of a practice run.

RU: Не нужно: результата, которому можно верить, пока нет. Сегодня можно проверить метод: одинаковые входные данные и бюджет для двух поисков, жёсткий порядок шагов и файлы, по которым видно изменение. Проверку файлов можно попробовать самому на нашем дашборде, на учебной копии пробного прогона.

Answers: **Yelzhan** · Facts: F10, F14, F17, F24, V04

### 11. What is new here? PID control and grid search are decades old.

> The methods are standard, and we say so. Our contribution is a fair, checkable comparison of two ways to tune a controller. It is built to catch results chosen afterwards because they look good, and edited files: equal budgets, identical inputs, rules fixed before the test, and a file check. We do not claim a new control method or a new search.

RU: Методы стандартные, и мы этого не скрываем. Наш вклад это честное и проверяемое сравнение двух способов настройки регулятора. Оно сделано так, чтобы ловить результаты, выбранные задним числом, и подправленные файлы. На новый метод управления или поиска мы не претендуем.

Answers: **Sanzhar** · Facts: V01, V02, F10, F14, F17

### 12. How does it stop cherry-picking?

> It answers four unfair ways to win. More tries: both searches get the same budget, and the code counts every try. A test seen before: the final cases are new and used once. The best of many runs: the final test runs once, and every attempt is logged. An edited result file: the file check rejects it. It is a procedure, not a lock.

RU: Стенд отвечает на четыре нечестных способа выиграть. Больше попыток: бюджет у поисков одинаковый, и его считает код. Уже виденная проверка: финальные случаи новые и используются один раз. Лучший из многих прогонов: финальная проверка одна, каждая попытка записана. Подправленный файл: проверка файлов его отклоняет.

Answers: **Sanzhar** · Facts: V02, V03, F10, F15

### 13. How is the hidden test set protected?

> The final test cases are created only after the attempt is written into a log. Guards in the code stop an accidental early look, and a repeated attempt stays visible in the log. It is a procedure with a teammate's review, not a lock: deliberate access remains possible, and we say so.

RU: Случаи для финальной проверки создаются только после записи попытки в журнал. Защита в коде не даёт случайно заглянуть раньше времени, а повторная попытка остаётся видна в журнале. Это порядок работы с проверкой товарищем по команде, а не замок: намеренный доступ остаётся возможным.

Answers: **Yelzhan**, Sanzhar adds detail · Facts: F29, F15, F16, T02

### 14. Was the test really run only once? How do we know?

> It has not been run at all yet. When it is, the attempt is written into a log before any test case is created, and the log is saved with the results, even after an interruption. A second run needs a written reason and shows in the log. The log covers recorded attempts: it is an audit trail, not a lock.

RU: Его ещё не запускали вообще. Когда запустят, попытка записывается в журнал до создания случаев, и журнал сохраняется вместе с результатами, даже если запуск прервался. Второй запуск требует письменного объяснения и виден в журнале. Журнал отражает записанные попытки: это след для проверки, а не замок.

Answers: **Sanzhar** · Facts: F24, V03, F29, T03, T02

### 15. How big is the difference, and how sure are you?

> There is nothing to report yet: the final comparison has not been run. When it is, we will give the median difference in tracking error between the two searches, an interval that shows how uncertain it is, and the number of failed runs for each search. What counts as a practical difference is written in our rule before the test, not chosen afterwards.

RU: Сообщать пока нечего: финальное сравнение не проводилось. Когда проведём, назовём медиану разницы ошибки между поисками, интервал вокруг неё и число сбойных прогонов у каждого поиска. Что считать практической разницей, записано в правиле до проверки.

Answers: **Sanzhar** · Facts: F24, F27, V05, T05

### 16. How do you decide the outcome? What if the two searches come out the same?

> By a rule written before the test. It has four outcomes: cross-entropy search gave lower tracking error, the grid gave lower tracking error, no practical difference, or unclear. If they come out the same, that is the finding, and we report it. Once the rules are signed, changing them needs a new version and new unseen cases, on record.

RU: По правилу, записанному до проверки. Исходов четыре: меньшая ошибка у кросс-энтропии, меньшая ошибка у сетки, практической разницы нет, неясно. Если поиски окажутся равны, это и есть результат, и мы его сообщим. После подписания правило можно поменять только новой версией и на новых случаях, с записью.

Answers: **Sanzhar** · Facts: V05, F27, T08

### 17. Why only two search methods? Why not a modern one?

> The comparison is fixed to two on purpose. Our rules name one main comparison before the test: cross-entropy search against a grid with the same budget. With only three settings, a more advanced method would add complexity. A third search, exploratory Bayesian optimization, is started outside the comparison, on practice cases only. We draw no conclusion from it.

RU: Сравнение ограничено двумя поисками намеренно. В правилах до проверки названо одно главное сравнение: кросс-энтропия против сетки с тем же бюджетом. Настроек всего три, и более сложный метод только добавил бы сложности. Третий поиск, пробная байесовская оптимизация, начат вне сравнения и только на пробных случаях; выводов из него мы не делаем.

Answers: **Sanzhar** · Facts: T09, F34, V07, T10

### 18. Why is a plain grid the rival? Is that not too weak?

> With only three settings, a grid is a natural rival: simple, and with nothing random in it. Both searches get the same number of tries, so a difference would come from the way they search, not from extra computing. If the more complex search gives no gain over a plain grid on the same budget, that is worth knowing.

RU: Когда настроек всего три, сетка это естественный соперник: она простая, и в ней нет ничего случайного. Попыток у обоих поисков поровну, поэтому разница зависит от способа поиска, а не от лишних вычислений. Если более сложный поиск не даёт выигрыша перед сеткой при том же бюджете, это тоже полезно знать.

Answers: **Sanzhar** · Facts: F07, F09, F10, F33

### 19. Your model is very simple. Did you try a harder one?

> Yes, we started one, as exploratory work outside the comparison. It is a second-order model: two equations in a row instead of one, plus the same delay. So far it is an illustration only: we looked at its output on practice inputs under one fixed controller, and no search was tuned on it. The comparison itself stays on the one-equation model.

RU: Да, начали, как пробную работу вне сравнения. Это модель второго порядка: два уравнения подряд вместо одного и та же задержка. Пока это только иллюстрация: мы посмотрели её отклик на пробных входах при одном заданном регуляторе, поиск на ней не настраивали. Само сравнение остаётся на модели из одного уравнения.

Answers: **Sanzhar** · Facts: V07, T10

### 20. Can I test my own search method on your bench?

> That is our next step, already started as exploratory work. You write your search as a small plug-in. Every search in a run gets the same practice cases in the same order, the same number of tries and the same score. The report has one row per search and no ranking. It runs on practice cases only, so it is an illustration, not evidence.

RU: Это наш следующий шаг, он уже начат как пробная работа. Свой поиск пишется как небольшая вставка. Каждый поиск в запуске получает одни и те же пробные случаи в одном порядке, столько же попыток и тот же счёт. В отчёте по строке на поиск, без мест. Работает только на пробных случаях, поэтому это иллюстрация, а не доказательство.

Answers: **Yelzhan** · Facts: V07, T10

### 21. Could this be used in the real world?

> The recipe could be reused wherever two tuning methods are compared: the same budget for each, rules fixed before the test, one final test on unseen cases, and a file check. The model could not: it is one simplified equation without units. So we make no claim about a real engine or reactor.

RU: Рецепт можно применить везде, где сравнивают два метода настройки: одинаковый бюджет, правила до проверки, одна финальная проверка на новых случаях и проверка файлов. Модель применить нельзя: это одно упрощённое уравнение без единиц измерения. Поэтому о реальном двигателе или реакторе мы ничего не утверждаем.

Answers: **any teammate**, Sanzhar if the jury presses · Facts: F10, F12, F14, F17, F05

### 22. What did you learn?

This one is personal: change the words until they are true for you.

> That a fair comparison takes more work than the search itself. Most of our effort went into rules, tests and checks, not into the two methods. And we learned to say "not yet" instead of showing a number we could not defend.

RU: Что честное сравнение требует больше работы, чем сам поиск. Больше всего сил ушло на правила, тесты и проверки, а не на два метода. И мы научились говорить «пока нет» вместо числа, которое не можем защитить.

Answers: **any teammate** · Facts: F21, F27 (the rest is a personal answer)

### 23. What would you do with more time?

> The next steps are already fixed: sign the rules, tune both searches once, run the final test once, and report the outcome, whatever it is. After that the bench opens, so that others can plug in their own search. We would also repeat the runs on a second computer, because exact repeats are shown on one computer only.

RU: Следующие шаги уже определены: подписать правила, один раз настроить оба поиска, один раз провести финальную проверку и сообщить итог, какой бы он ни был. Потом стенд открывается: другие смогут подключить свой поиск. Ещё мы повторили бы прогоны на втором компьютере: точный повтор показан только на одном.

Answers: **any teammate** · Facts: F26, F27, F20, V07

## Short follow-ups

One or two sentences each. Anyone may answer. Then stop.

### Traps: the question offers you a word. Do not take it.

| Question | Say | По-русски |
|---|---|---|
| So this is a fusion engine model? | No. It is one simplified equation: no plasma, no reactor, no engine. | Нет. Это одно упрощённое уравнение: без плазмы, реактора и двигателя. |
| So your controller is an AI controller? | No. It is a standard controller with three settings. The automatic part is only the search that tunes them. | Нет. Это стандартный регулятор с тремя настройками. Автоматическая часть это только поиск, который их подбирает. |
| Is cross-entropy search really AI? | It is a classic search method that uses random sampling. People label it differently. We call it automatic tuning and claim nothing more. | Это классический метод поиска со случайной выборкой. Называют его по-разному. Мы называем его автоматической настройкой и больше ничего не заявляем. |
| Is the third search machine learning? | We do not call it that. It is an exploratory search that keeps a simple model of the scores it has seen and uses it to choose the next try. It is outside the comparison. | Мы так его не называем. Это пробный поиск: он строит простую модель уже полученных оценок и по ней выбирает следующую попытку. В сравнение он не входит. |
| So your files are tamper-proof? | No. The check shows that a file changed after it was recorded. It does not stop someone who rewrites the files and the fingerprints together. | Нет. Проверка показывает, что файл изменили после записи. Она не остановит того, кто перепишет и файлы, и отпечатки вместе. |
| So it cannot be cheated? | It can. Deliberate access to the final cases is possible, and someone who rewrites the files and the fingerprints together passes the file check. It is a procedure with an audit trail, not a lock. | Можно. Намеренный доступ к финальным случаям возможен, а тот, кто перепишет и файлы, и отпечатки вместе, проверку файлов пройдёт. Это порядок работы с журналом, а не замок. |
| Your benchmark is pre-registered, right? | Not yet. The rules are written but not signed, so we do not call it that. | Пока нет. Правила написаны, но не подписаны, поэтому мы так его не называем. |
| Which one won on your practice data? | We do not know yet. A handful of practice cases is too few to tell. The final comparison has not been run. | Пока не знаем. Нескольких пробных случаев мало, чтобы судить. Финальное сравнение не проводилось. |
| The test is quick. Why not run it now? | Because the rules are not signed. Rules chosen after a result could favour one method. | Потому что правила не подписаны. Правила, выбранные после результата, могут подыграть одному из методов. |
| When exactly will you run the final test? | After the rules are signed. The date is not fixed, so we do not promise one. | После подписания правил. Дата не назначена, поэтому мы её не обещаем. |
| How many repeated runs matched? | Repeated synthetic runs gave identical files on the same computer. We are checking the exact count in our records, so I will not give a number today. | Повторные пробные прогоны дали одинаковые файлы на том же компьютере. Точное число мы сверяем по записям, поэтому сегодня я его не назову. |
| Same numbers on another computer? | On the same Mac: byte for byte. On other computers we have not shown it. | На том же Mac: байт в байт. На других компьютерах мы этого не показывали. |
| Did I just change your real results? | No. You changed a demo copy of a practice run. The real files were only read, and the copy is deleted. | Нет. Вы изменили учебную копию пробного прогона. Настоящие файлы только читались, а копия удалена. |

Facts: F05, F07, T01, F08, V07, F17, F28, V08, T02, F24, N03, N04, F14, V06, N05, F20, V04, N07.

### Plain words

| Question | Say | По-русски |
|---|---|---|
| What is your contribution? | A fair, checkable comparison of two ways to tune a controller, built to catch results chosen afterwards because they look good, and edited files. | Честное и проверяемое сравнение двух способов настройки регулятора. Оно сделано так, чтобы ловить результаты, выбранные задним числом, и подправленные файлы. |
| What does "cherry-picked" mean? | Chosen afterwards because it looks good: the best run, the best test, the best rule. Our bench fixes these choices before the result. | Выбрано задним числом, потому что хорошо выглядит: лучший прогон, лучшая проверка, лучшее правило. Стенд закрепляет этот выбор до результата. |
| What does "dev split" on your slide mean? | It is our practice data: a few cases for building and showing the bench. Anything made from it is an illustration, not evidence. The cases of the final test are separate. | Это наши пробные данные: несколько случаев, чтобы строить и показывать стенд. Всё, что по ним сделано, это иллюстрация, а не доказательство. Случаи финальной проверки хранятся отдельно. |
| What does "exploratory" mean? | Extra work outside the planned comparison. It runs on practice cases only, and we draw no conclusion from it. | Дополнительная работа вне запланированного сравнения. Она идёт только на пробных случаях, и выводов из неё мы не делаем. |
| What is a fingerprint? | A short code computed from a file. Change the file and the code changes. | Короткий код, вычисленный по файлу. Меняется файл, меняется и код. |
| What is a PID controller? | A standard controller with three settings. One reacts to the error now, one to the error added up over time, one to how fast it changes. | Стандартный регулятор с тремя настройками. Одна отвечает за ошибку сейчас, вторая за ошибку, накопленную со временем, третья за скорость её изменения. |
| What does "budget" mean? | The number of settings each search may try. It is the same for both. | Число настроек, которое разрешено попробовать каждому поиску. Оно одинаково для обоих. |
| How do you score a run? | By total tracking error: the gap between target and value, added up over the whole run. Lower is better. | По суммарной ошибке: разрыв между целью и величиной, сложенный за весь прогон. Чем меньше, тем лучше. |
| What is a failed run? | A run that breaks or gives a value that is not a number. It is counted, never dropped, and during tuning it uses up budget. | Прогон, который оборвался или дал не число. Его считают, а не выбрасывают, и при настройке он расходует бюджет. |
| Why the median and not the average? | A failed run counts as the worst possible value. A median still works then, because it only needs the values in order. An average would not. | Сбойный прогон считается худшим возможным значением. Медиана при этом работает, потому что ей нужен только порядок значений. Среднее не сработало бы. |
| Where does cross-entropy search come from? | From a published 2005 tutorial. Ours is written in plain numerical code, with no extra library. | Из опубликованного руководства 2005 года. Наш вариант написан обычным числовым кодом, без лишних библиотек. |
| Why not keep the test seeds secret? | Then a reviewer could not repeat the test. We chose repeatability, and we say that deliberate access remains possible. | Тогда проверяющий не смог бы повторить проверку. Мы выбрали повторяемость и прямо говорим, что намеренный доступ остаётся возможным. |
| Where is the final test data? | Not generated yet. It is created only after the attempt is logged. | Ещё не создано. Оно появляется только после записи попытки в журнал. |
| How long have you worked on it? | The code repository was started on 23 November 2026. [Then say truthfully what came before.] | Репозиторий с кодом создан 23 ноября 2026 года. [Дальше честно сказать, что было до этого.] |

Facts: V01, N02, N03, V07, N07, F07, F10, F11, T06, F34, F35, T02, F29, T03, V05, T05, F36.

## Words to keep out of every answer

- Any claim that one search is better, wider than the answers above.
- "Winner", "won", "beat": there is no result. The only allowed use is "not a winner".
- Planned numbers: the size of the final test, the number of tries, the margin. A date for the final test.
- "Pre-registered", "signed", "frozen": the rules are written, not signed.
- "Tamper-proof", "cannot be cheated", "guarantee". The file check catches a changed file. The unseen cases are guarded by a procedure, not by a lock.
- "AI" for our method or our controller, outside the one sentence of answer 4. Answer 8 says that we used AI assistants as tools: that is a different thing and stays.
- The project's banned wording: AI-powered, AI controller, machine learning, neural network, validated, realistic, breakthrough, first, fusion engine simulator.
- "Thrust" and "Mars" as claims. The dashboard says "output". The Mars picture carries the label "Illustrative example. The mission is not simulated; only the controller's response is real." If asked, read that label and add nothing.
- A count of matched pairs of repeated runs.
- Internal labels of the project: gate and milestone codes, document codes, source codes. Say it in plain words.

The jury may use these words in a question. Do not repeat them in the answer.

Facts: F42, T01, T02, T11, N04, N05, N09.

## Check with Sanzhar before use

These points wait for his yes. Until then, say the answer as written and add nothing.

1. The contribution line and the word "fair" (answers 3 and 11): see `REFRAME.md`, section 5.
2. Answer 4. The project's wording rules allow the sentence about the title only after the evaluation; before that the word is "planned". The answer says both: the sentence, and "a planned step".
3. Answers 17, 19 and 20 and the end of answer 23 talk about exploratory work. It is on branches that are not merged and not reviewed by a person. If the team decides not to show it, answer instead: "A third search and a harder model are not part of this study." For question 20: "Not yet. The bench is not open to other searches today."
4. The follow-up "Where is the final test data?": that the final test cases have not been generated.
5. Answer 23: that repeating the runs on a second computer is a plan of the team.
6. Answer 8: the written rules for AI assistants are marked "proposed" in the repository.

## Sources

Fact numbers: F01 to F43 are in `SOURCES.md` in the folder above, N01 to N09 in `SOURCES-v2.md`, V01 to V08 in `SOURCES-v3.md`, T01 to T13 in `reports/texts-sources.md`. Each fact has a file and a line.

Where the questions come from: the 16 questions of version 1 (built on the science owner's own answers in the package, `01-Jury-materials/Jury-Q-and-A.md`, and on the drafts in `FIXES-FOR-SANZHAR.md`, section 6.2), the additions of version 2, and the questions that follow from the main line of version 3. This file replaces `qa/Jury-QA.md` of version 1 and `QA-additions.md` of version 2.
