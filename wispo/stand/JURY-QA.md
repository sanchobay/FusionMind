# Вероятные вопросы жюри · Likely jury questions

Короткие ответы, 2–3 предложения. Статус на 10.12.2026: правила написаны, не заморожены; итоговый защищённый прогон
не проводился. Чисел сравнения нет; если спросят — так и сказать.
Short answers, 2–3 sentences. Status on 10 Dec 2026: rules drafted, not frozen; the final protected run has not been
run. There is no comparison number; if asked, say so.

### 1. Зачем это нужно? · Why does this matter?
- RU: Многие заявления «метод X лучше» нельзя проверить: неизвестно, были ли у методов равные условия. Мы делаем сравнение, которое любой может перепроверить: правила записаны заранее, а каждый файл защищён отпечатком.
- EN: Many claims that "method X is better" cannot be checked: nobody knows whether the methods had equal conditions. We make a comparison anyone can re-check: rules written in advance, every file protected by a fingerprint.

### 2. Почему только одна модель? · Why only one model?
- RU: Модель из одного уравнения позволяет проверить каждое звено протокола полностью и быстро, а прогон воспроизводится на любом ноутбуке. Более сложная модель — необязательный следующий этап (Tier 2), и мы прямо говорим, что о реальной технике результат ничего не скажет.
- EN: A one-equation model lets us check every link of the protocol fully and quickly, and anyone can repeat the run on a laptop. A richer model is an optional next stage (Tier 2), and we say plainly that the result says nothing about real hardware.

### 3. А если разницы не окажется? · What if there is no difference?
- RU: Это полноценный исход правила: «практическая эквивалентность по слежению». Мы заранее обязались опубликовать любой из четырёх исходов, включая «нет вывода».
- EN: That is a full outcome of the rule: "practical equivalence in tracking". We committed in advance to publish any of the four outcomes, including "no conclusion".

### 4. Чем это отличается от обычного сравнения? · How is this different from an ordinary comparison?
- RU: В обычном сравнении правила часто выбирают после того, как увидели числа. У нас бюджет, случаи, сид, метрика и правило решения фиксируются до прогона, прогон один, а все попытки записываются и раскрываются.
- EN: In an ordinary comparison the rules are often chosen after seeing the numbers. Here budget, cases, seed, metric and decision rule are fixed before the run, there is one run, and every attempt is recorded and disclosed.

### 5. Где здесь ИИ и при чём тут термояд? · Where is the AI, and what does fusion have to do with it?
- RU: Название — направление исследования; ИИ-регулятор и симуляция термоядерного двигателя не реализованы, и мы этого не утверждаем. Реализовано честное сравнение двух методов автоматической настройки регулятора — шаг, который нужен до любых заявлений об «умном» управлении.
- EN: The title names the research direction; no AI controller or fusion-engine simulation is implemented, and we do not claim one. What is built is a fair comparison of two automatic tuning methods for a controller: a step needed before any claim about "intelligent" control.

### 6. Почему вы ещё не показали результат? · Why is there no result yet?
- RU: Мы не запускаем итоговый прогон, пока правила не заморожены: иначе это было бы то самое нечестное сравнение. Исход появится на QR-сайте, каким бы он ни был.
- EN: We do not run the final comparison before the rules are frozen: otherwise it would be exactly the unfair comparison we warn about. The outcome will appear on the QR site, whatever it is.

### 7. Откуда порог 0,5 и 400 случаев? · Where do the 0.5 margin and 400 cases come from?
- RU: Это предложенные значения протокола (ADR-007, часть B): порог 0,5 IAE, 400 проверочных случаев, не больше 20 отказов на метод. Они станут окончательными только при заморозке; обоснование по dev-данным в `docs/dev-analysis/` помечено как предварительное.
- EN: These are the protocol's proposed values (ADR-007 Part B): margin 0.5 IAE, 400 check cases, at most 20 failures per method. They become final only at the freeze; the dev-data rationale in `docs/dev-analysis/` is marked preliminary.

### 8. А сертификат нельзя подделать? · Can't the certificate be faked too?
- RU: Изменение любого байта ловится. Кто перепишет и файлы, и сертификат, получит другую печать, поэтому печать сверяют с выданной заранее; в проекте её дополнительно держит история Git и теги заморозки.
- EN: A change of any byte is caught. Someone who rewrites both the files and the certificate gets a different seal, so the seal is compared with the one issued earlier; in the project, Git history and freeze tags hold it too.

### 9. Почему именно сетка и перекрёстная энтропия? · Why grid search vs cross-entropy?
- RU: Сетка — простой и понятный эталон, перекрёстная энтропия — распространённый стохастический поиск. Обоим даётся одинаковый бюджет (предложено: 1000 оценок), поэтому сравниваются методы, а не количество попыток.
- EN: The grid is a simple, transparent baseline; cross-entropy is a common stochastic search. Both get the same budget (proposed: 1,000 evaluations), so the methods are compared, not the number of tries.

### 10. Могут ли этим пользоваться другие? · Can others use it?
- RU: Да: шаг 4 лабы и команда `python -m fusionmind_judge check` проверяют любой CSV с ошибками по случаям по тем же трём правилам и выдают сертификат. Формат описан в `docs/CHECK-YOUR-OWN.md`.
- EN: Yes: step 4 of the lab and `python -m fusionmind_judge check` check any CSV of per-case errors by the same three rules and issue a certificate. The format is in `docs/CHECK-YOUR-OWN.md`.

Не говорить · Do not say: «ИИ управляет термоядом», «доказали, что C лучше», «проверено на реальных данных», любое число сравнения C и B2.
"AI controls fusion", "we proved C is better", "validated on real data", any C-vs-B2 number.
